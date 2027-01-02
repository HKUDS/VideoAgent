"""Light mode on an OpenAI-compatible endpoint other than OpenRouter (e.g. Ollama), offline."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

try:
    import numpy  # Load before tests swap sys.modules; optional outside local transcription.
except ImportError:
    numpy = None

import videoagent_cli as cli
import videoagent_light as light
import videoagent_pi as pi
from videoagent_pi.worker import dispatch
from videoagent_pi.workspace import ffmpeg

LOCAL = {"base_url": "http://127.0.0.1:11434/v1/", "api_key": "ollama", "video_input": "frames",
         "audio_input": False, "context_window": 65536}
MODELS = {"agent": "local-agent", "video_understanding": "local-vision", "transcription": "local:base",
          "speech": "none", "voice": "none"}


def reply(text):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])


class Endpoint(unittest.TestCase):
    def test_default_is_openrouter(self):
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "k"}):
            self.assertEqual(light.endpoint(), (light.BASE_URL, "k"))
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(ValueError):
            light.endpoint()

    def test_provider_literal_and_env_key(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(light.endpoint(LOCAL), ("http://127.0.0.1:11434/v1", "ollama"))
            self.assertEqual(light.endpoint({"base_url": "http://h/v1"})[1], "local")
            with self.assertRaises(ValueError):
                light.endpoint({"base_url": "http://h/v1", "api_key_env": "MY_KEY"})
        with patch.dict(os.environ, {"MY_KEY": "secret"}):
            self.assertEqual(light.endpoint({"base_url": "http://h/v1", "api_key_env": "MY_KEY"})[1], "secret")
        for bad in ({"base_url": "file:///etc"}, {}, "http://h"):
            with self.assertRaises(ValueError):
                light.endpoint(bad if bad else {"api_key": "x"})

    def test_local_transcription_names(self):
        self.assertEqual(light.local_transcription("local:large-v3"), "large-v3")
        self.assertEqual(light.local_transcription("local:"), "large-v3")
        self.assertIsNone(light.local_transcription("openai/whisper-large-v3-turbo"))


class Session(unittest.TestCase):
    def test_speech_can_be_disabled(self):
        session = light.LightSession(MagicMock(), MODELS)
        with self.assertRaises(ValueError):
            session.speak("hello")
        session.client.audio.speech.create.assert_not_called()

    def test_local_transcription_skips_the_api(self):
        session = light.LightSession(MagicMock(), MODELS)
        with patch("videoagent_light.transcribe_locally", return_value="olá") as local:
            self.assertEqual(session.transcribe(Path("a.wav")), "olá")
        local.assert_called_once_with(Path("a.wav"), "base")
        session.client.audio.transcriptions.create.assert_not_called()


class Routing(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)

    def test_cli_passes_provider(self):
        cli.CONFIG.parent.mkdir(parents=True)
        cli.CONFIG.write_text("mode: light\nprovider: {base_url: 'http://127.0.0.1:11434/v1'}\n"
                              "models: {agent: local-agent}\n")
        with patch("videoagent_pi.run_pi", return_value=0) as run:
            cli.main(["run", "--prompt", "test"])
        self.assertEqual(run.call_args.args[2], {"base_url": "http://127.0.0.1:11434/v1"})
        self.assertEqual(run.call_args.args[0]["agent"], "local-agent")

    def test_chat_harness_respects_frame_input_and_forgets_images(self):
        cli.CONFIG.parent.mkdir(parents=True)
        cli.CONFIG.write_text("mode: light\nharness: chat\n"
                              "provider: {base_url: 'https://gateway.example/v1', api_key_env: TEST_TOKEN, video_input: frames}\n"
                              "models: {agent: org/chat, video_understanding: org/vision}\n")
        Path("clip.mp4").write_bytes(b"video")
        media = {"streams": [{"codec_type": "video", "duration": "2"}], "format": {"duration": "3"}}
        with patch.dict(os.environ, {"TEST_TOKEN": "test-key"}), patch("videoagent_light.OpenAI") as factory, \
                patch("videoagent_pi.workspace.run", return_value=json.dumps(media)), \
                patch("videoagent_pi.vision.excerpt_frames", return_value=[b"a", b"b"]) as frames, \
                patch("builtins.input", side_effect=["describe", "why?", "/exit"]):
            create = factory.return_value.__enter__.return_value.chat.completions.create
            create.side_effect = [reply("two shots"), reply("the color changes")]
            self.assertEqual(cli.main(["run", "--video", "clip.mp4"]), 0)
        frames.assert_called_once_with(Path("clip.mp4"), 0, 2)
        first, second = [call.kwargs for call in create.call_args_list]
        self.assertEqual(first["model"], "org/vision")
        parts = first["messages"][-1]["content"]
        self.assertIn("describe", parts[0]["text"])
        self.assertEqual([p["type"] for p in parts], ["text", "image_url", "image_url"])
        self.assertEqual(parts[1]["image_url"]["url"], "data:image/jpeg;base64,YQ==")
        self.assertEqual(second["model"], "org/chat")
        self.assertEqual(second["messages"][-3]["content"], "describe")
        self.assertNotIn("base64", json.dumps(second))

    def test_chat_frame_errors_do_not_fall_back_to_sending_the_clip(self):
        path = Path("clip.mp4")
        session = light.LightSession(MagicMock(), MODELS, use_frames=True)
        path.write_bytes(b"video")
        with patch("videoagent_pi.vision.probe", return_value={"video": {"duration": "2"}}), \
                patch("videoagent_pi.vision.excerpt_frames", return_value=[]):
            with self.assertRaisesRegex(ValueError, "No frames"):
                session.ask("describe", path)
        with path.open("wb") as stream:
            stream.truncate(light.MAX_MEDIA_BYTES + 1)
        with self.assertRaisesRegex(ValueError, "16 MiB"):
            session.ask("describe", path)
        session.client.chat.completions.create.assert_not_called()
        self.assertFalse(session.history)

    def test_worker_uses_provider_endpoint(self):
        env = {"VA_API_KEY": "ollama", "VA_BASE_URL": "http://127.0.0.1:11434/v1", "VA_MODELS": "{}",
               "VA_PROVIDER": json.dumps(LOCAL)}
        with patch.dict(os.environ, env, clear=True), patch("videoagent_light.OpenAI") as client, \
                patch("videoagent_pi.worker.analyze"):
            dispatch("view_video", {"path": "clip.mp4", "question": "?"})
        self.assertEqual(client.call_args.kwargs["api_key"], "ollama")
        self.assertEqual(client.call_args.kwargs["base_url"], "http://127.0.0.1:11434/v1")

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs FFmpeg")
    def test_frames_and_audio_fallbacks(self):
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24", "-f", "lavfi", "-i", "sine",
               "-t", "4", "-c:v", "libx264", "-c:a", "aac", "clip.mp4")
        client = MagicMock()
        client.chat.completions.create.return_value = reply("a test pattern")
        env = {"VA_API_KEY": "ollama", "VA_BASE_URL": "http://h/v1", "VA_MODELS": json.dumps(MODELS),
               "VA_PROVIDER": json.dumps(LOCAL)}
        with patch.dict(os.environ, env), patch("videoagent_light.OpenAI") as factory, \
                patch("videoagent_light.transcribe_locally", return_value="beep"):
            factory.return_value.__enter__.return_value = client
            seen = dispatch("view_video", {"path": "clip.mp4", "question": "What is shown?", "start": 1, "duration": 2})
            heard = json.loads(dispatch("listen_audio", {"path": "clip.mp4", "question": "Music?"})[0]["text"])
        self.assertEqual(seen[0]["text"], "a test pattern")
        parts = client.chat.completions.create.call_args.kwargs["messages"][0]["content"]
        self.assertEqual(client.chat.completions.create.call_args.kwargs["model"], "local-vision")
        self.assertEqual([p["type"] for p in parts], ["text", "image_url", "image_url"])
        self.assertIn("1.5", parts[0]["text"])
        self.assertEqual(heard["transcript"], "beep")
        self.assertIn("I:", heard["loudness"])
        self.assertIn("no audio understanding", heard["note"])
        self.assertEqual(client.chat.completions.create.call_count, 1)  # audio never sent to the endpoint

    @unittest.skipUnless(pi.SDK.is_dir() and shutil.which("node"), "run videoagent setup-pi")
    def test_pi_resolves_a_custom_endpoint_model(self):
        env = dict(os.environ, HOME=str(Path.cwd()), VA_PI_DIR=str(pi.SDK), VA_MODELS=json.dumps(MODELS),
                   VA_OPTIONS=json.dumps({"prompt": None}), VA_BASE_URL="http://127.0.0.1:9/v1",
                   VA_API_KEY="ollama", VA_PROVIDER=json.dumps(dict(LOCAL, name="Ollama")))
        env.pop("OPENROUTER_API_KEY", None)
        result = subprocess.run(["node", str(pi.ROOT / "harness.mjs")], env=env, input="/tools\n/exit\n",
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Light mode | Pi | Ollama | local-agent", result.stdout)
        self.assertIn("edit_timeline", result.stdout)
        written = next(Path(".local/share/videoagent/pi/sessions").rglob("models.json"))
        self.assertNotIn("ollama\"", written.read_text().replace('"apiKey":"$VA_API_KEY"', ""))
        self.assertEqual(oct(written.stat().st_mode & 0o777), "0o600")




@unittest.skipUnless(shutil.which("ffmpeg"), "needs FFmpeg")
@unittest.skipIf(numpy is None, "local Whisper needs NumPy")
class LocalWhisper(unittest.TestCase):
    def test_decodes_with_ffmpeg_not_pyav(self):
        self.addCleanup(light._whisper.cache_clear)
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "tone.wav"
            ffmpeg("-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100", "-t", "1", str(wav))
            fake = MagicMock()
            fake.return_value.transcribe.return_value = ([SimpleNamespace(text=" olá ")], None)
            with patch.dict("sys.modules", {"faster_whisper": SimpleNamespace(WhisperModel=fake)}):
                self.assertEqual(light.transcribe_locally(wav, "base"), "olá")
            audio = fake.return_value.transcribe.call_args.args[0]
        self.assertEqual(audio.dtype.name, "float32")
        self.assertAlmostEqual(len(audio), 16000, delta=200)


if __name__ == "__main__":
    unittest.main()
