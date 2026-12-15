"""Exercise the installed CLI and real SDK serialization without network calls."""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import httpx
import yaml
from openai import OpenAI

import videoagent_cli as cli


class LightModeTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(workspace.name)
        self.out, self.err = io.StringIO(), io.StringIO()
        self.requests = []
        self.replies = []
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(redirect_stdout(self.out))
        stack.enter_context(redirect_stderr(self.err))
        stack.enter_context(patch.dict(os.environ, OPENROUTER_API_KEY="test-key"))
        stack.enter_context(patch("videoagent_light.OpenAI", side_effect=self.client))

    def client(self, **kwargs):
        def handle(request):
            self.assertEqual(request.url.host, "openrouter.ai")
            self.assertEqual(request.headers["Authorization"], "Bearer test-key")
            self.requests.append(request)
            return self.replies.pop(0)

        return OpenAI(http_client=httpx.Client(transport=httpx.MockTransport(handle)), **kwargs)

    def reply(self, text):
        self.replies.append(httpx.Response(200, json={
            "choices": [{"index": 0, "message": {"role": "assistant", "content": text}}]
        }))

    def test_old_workspace_and_temporary_override(self):
        cli.main(["init"])
        original = "llm: {}\n"
        cli.CONFIG.write_text(original)
        cli.main(["init", "--mode", "light"])
        with patch.object(cli.subprocess, "call", return_value=0) as research:
            self.assertEqual(cli.main(["run"]), 0)
            research.assert_called_once_with([sys.executable, str(cli.APP / "main.py")])
            self.reply("ok")
            self.assertEqual(cli.main(["run", "--mode", "light", "--harness", "chat", "--prompt", "test"]), 0)
        self.assertEqual(cli.CONFIG.read_text(), original)
        self.assertEqual(json.loads(self.requests[0].content)["model"], "~deepseek/deepseek-flash-latest")

    def test_workspace_mode_and_explicit_research(self):
        cli.main(["init", "--mode", "light"])
        self.assertEqual(yaml.safe_load(cli.CONFIG.read_text())["mode"], "light")
        with patch.object(cli.subprocess, "call", return_value=7):
            self.assertEqual(cli.main(["run", "--mode", "research"]), 7)
        Path("environment/config/graph.txt").unlink()
        self.reply("ok")
        self.assertEqual(cli.main(["run", "--harness", "chat", "--prompt", "hello"]), 0)

    def test_one_shot_and_interactive_video(self):
        cli.CONFIG.parent.mkdir(parents=True)
        cli.CONFIG.write_text("mode: light\nharness: chat\nmodels: {agent: org/chat, video_understanding: org/video}\n")
        Path("clip.mp4").write_bytes(b"abc")
        self.reply("First scene")
        self.reply("Next turn")
        with patch("builtins.input", side_effect=["describe", "why?", "/exit"]):
            self.assertEqual(cli.main(["run", "--video", "clip.mp4"]), 0)
        first, second = [json.loads(r.content) for r in self.requests]
        self.assertEqual(self.requests[0].url.path, "/api/v1/chat/completions")
        self.assertEqual(first["model"], "org/video")
        self.assertEqual(first["messages"][-1]["content"][1], {
            "type": "video_url", "video_url": {"url": "data:video/mp4;base64,YWJj"}
        })
        self.assertEqual(second["model"], "org/chat")
        self.assertNotIn(b"base64", self.requests[1].content)
        self.assertEqual(second["messages"][-2]["content"], "First scene")
        self.reply("Shot list")
        self.assertEqual(cli.main(["run", "--video", "clip.mp4", "--prompt", "shots"]), 0)
        self.assertIn("Shot list", self.out.getvalue())

    def test_audio_commands(self):
        Path("voice sample.wav").write_bytes(b"test input")
        wav = b"RIFF\x04\x00\x00\x00WAVE"
        self.replies.extend([
            httpx.Response(200, json={"text": "Hello"}),
            httpx.Response(200, headers={"Content-Type": "audio/wav"}, content=wav),
        ])
        with patch("builtins.input", side_effect=["/transcribe voice sample.wav", "/speak Hello", "/exit"]):
            self.assertEqual(cli.main(["run", "--mode", "light", "--harness", "chat"]), 0)
        stt, tts = self.requests
        self.assertEqual(stt.url.path, "/api/v1/audio/transcriptions")
        self.assertIn(b"openai/whisper-large-v3-turbo", stt.content)
        self.assertIn(b"test input", stt.content)
        self.assertNotIn(b"voice sample", stt.content)
        self.assertEqual(tts.url.path, "/api/v1/audio/speech")
        self.assertEqual(json.loads(tts.content), {
            "model": "google/gemini-2.5-flash-tts", "input": "Hello", "voice": "Kore", "response_format": "wav"
        })
        self.assertEqual(next(Path(".").glob("narration-*.wav")).read_bytes(), wav)

    def test_invalid_inputs_do_not_call_openrouter(self):
        for args in (["--mode", "other"], ["--mode", "research", "--prompt", "x"],
                     ["--mode", "light", "--harness", "chat", "--video", "file.txt", "--prompt", "x"]):
            with self.assertRaises(SystemExit):
                cli.main(["run", *args])
        del os.environ["OPENROUTER_API_KEY"]
        with self.assertRaises(SystemExit):
            cli.main(["run", "--mode", "light", "--prompt", "x"])
        self.assertIn("OPENROUTER_API_KEY", self.err.getvalue())
        self.assertFalse(self.requests)

    def test_provider_failure_no_retry_or_response_leak(self):
        self.replies.append(httpx.Response(403, json={"error": {"message": "sensitive response"}}))
        with self.assertRaises(SystemExit) as caught:
            cli.main(["run", "--mode", "light", "--harness", "chat", "--prompt", "x"])
        self.assertEqual(caught.exception.code, 1)
        self.assertEqual(len(self.requests), 1)
        self.assertIn("403", self.err.getvalue())
        self.assertNotIn("sensitive response", self.err.getvalue())

    def test_failed_answer_recovers_without_resending_video(self):
        Path("test.webm").write_bytes(b"video")
        self.replies.append(httpx.Response(200, text="not a chat response"))
        self.reply("Recovered")
        with patch("builtins.input", side_effect=["/video test.webm", "describe", "hi", "/exit"]):
            self.assertEqual(cli.main(["run", "--mode", "light", "--harness", "chat"]), 0)
        self.assertIn("no choices", self.err.getvalue())
        self.assertIn("Recovered", self.out.getvalue())
        self.assertIn(b"data:video/webm", self.requests[0].content)
        self.assertNotIn(b"base64", self.requests[1].content)

    def test_clear_cancels_pending_upload_and_forgets_text(self):
        self.reply("One")
        self.reply("Two")
        turns = ["first", "/video unavailable.mp4", "/clear", "second", "/exit"]
        with patch("builtins.input", side_effect=turns):
            cli.main(["run", "--mode", "light", "--harness", "chat"])
        self.assertEqual(len(self.requests), 2)
        self.assertNotIn(b"first", self.requests[-1].content)

    def test_invalid_saved_mode_fails_closed(self):
        cli.CONFIG.parent.mkdir(parents=True)
        cli.CONFIG.write_text("mode: invalid\n")
        with self.assertRaises(SystemExit):
            cli.main(["run"])
        self.assertFalse(self.requests)

    def test_no_research_dependencies_needed(self):
        result = subprocess.run(
            [sys.executable, "-c",
             "import sys, videoagent_cli; videoagent_cli.main(['run','--mode','light','--harness','chat']); "
             "assert not {'torch','transformers','environment'}.intersection(sys.modules)"],
            input="/exit\n", capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Light mode", result.stdout)
