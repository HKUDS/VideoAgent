"""Offline CLI routing, workspace confinement and real FFmpeg integration."""

import base64
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import videoagent_cli as cli
import videoagent_pi as pi
from videoagent_pi.timeline import timeline
from videoagent_pi.worker import dispatch
from videoagent_pi.workspace import ffmpeg, files, local


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)

    def test_light_defaults_to_pi(self):
        with patch("videoagent_pi.run_pi", return_value=0) as run:
            cli.main(["run", "--mode", "light", "--prompt", "test"])
            self.assertEqual(run.call_args.args[0]["agent"], "~deepseek/deepseek-flash-latest")
            cli.CONFIG.parent.mkdir(parents=True)
            cli.CONFIG.write_text("mode: light\nmodels: {agent: custom/model}\n")
            cli.main(["run", "--resume"])
            self.assertEqual(run.call_args.args[0]["agent"], "custom/model")
            self.assertTrue(run.call_args.args[1].resume)
            self.assertEqual(run.call_count, 2)

    @unittest.skipUnless(pi.SDK.is_dir() and shutil.which("node"), "run videoagent setup-pi")
    def test_sdk_allowlist(self):
        env = dict(os.environ, OPENROUTER_API_KEY="offline-test", HOME=str(Path.cwd()),
                   VA_PI_DIR=str(pi.SDK), VA_MODELS=json.dumps({"agent": "~deepseek/deepseek-flash-latest"}),
                   VA_OPTIONS=json.dumps({"prompt": None}))
        result = subprocess.run(["node", str(pi.ROOT / "harness.mjs")], env=env, input="/tools\n/exit\n",
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("view_frame", result.stdout)
        self.assertIn("detect_scenes", result.stdout)
        self.assertIn("get_scene", result.stdout)
        self.assertIn("edit_timeline", result.stdout)
        self.assertNotIn("bash", result.stdout)

    def test_workspace_files(self):
        Path("link").symlink_to(Path.cwd().parent, target_is_directory=True)
        for path in ("../outside", "/tmp/data", "link/file", ".env", "environment/config/config.yml"):
            with self.assertRaises(ValueError):
                local(path)
        data = {"path": "notes/report.md", "text": "One. Two."}
        files("write_file", data)
        with self.assertRaises(FileExistsError):
            files("write_file", data)
        files("edit_file", dict(data, old="One", new="First"))
        self.assertEqual(files("read_file", data), "First. Two.")
        self.assertEqual(files("list_files", {}), ["notes/"])

    def test_media_uses_openrouter_credentials(self):
        with patch.dict(os.environ, OPENROUTER_API_KEY="test-only", VA_MODELS="{}"), \
                patch("videoagent_light.OpenAI") as client, patch("videoagent_pi.worker.analyze"):
            dispatch("view_video", {"path": "clip.mp4", "question": "Summarize."})
        self.assertEqual(client.call_args.kwargs["api_key"], "test-only")
        self.assertEqual(client.call_args.kwargs["base_url"], "https://openrouter.ai/api/v1")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_edit_export_and_verify(self):
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24", "-f", "lavfi", "-i", "sine",
               "-t", "2", "-c:v", "libx264", "-c:a", "aac", "input.mp4")
        ffmpeg("-f", "lavfi", "-i", "color=c=blue:size=192x144:rate=30", "-t", "1", "silent.mp4")
        ffmpeg("-f", "lavfi", "-i", "sine", "-t", "1", "sound.wav")
        ffmpeg("-i", "input.mp4", "-frames:v", "1", "frame.jpg")
        original = Path("input.mp4").read_bytes()
        for tool, path in [("view_image", "frame.jpg"), ("view_frame", "input.mp4"),
                           ("view_contact_sheet", "input.mp4")]:
            image = dispatch(tool, {"path": path, "at": 0.5})[1]
            self.assertTrue(base64.b64decode(image["data"]).startswith(b"\xff\xd8"))
        args = {"path": "demo.timeline"}
        timeline("create_timeline", dict(args, clips=[{"path": "input.mp4"}]))
        before = Path("demo.timeline").read_bytes()
        with self.assertRaises(ValueError):
            timeline("edit_timeline", dict(args, edits=[
                {"op": "adjust_volume", "index": 0, "volume": 0},
                {"op": "trim_clip", "index": 0, "end": 20},
            ]))
        self.assertEqual(Path("demo.timeline").read_bytes(), before)
        edits = [
            {"op": "trim_clip", "index": 0, "start": 0.25},
            {"op": "split_clip", "index": 0, "at": 1},
            {"op": "change_speed", "index": 1, "speed": 2},
            {"op": "crop", "index": 1, "x": 20, "y": 10, "width": 200, "height": 140},
            {"op": "adjust_volume", "index": 0, "volume": 0.25},
            {"op": "insert_clip", "path": "silent.mp4", "index": 0},
            {"op": "move_clip", "index": 0, "to": 2},
            {"op": "add_transition", "index": 1, "duration": 0.25},
            {"op": "add_audio", "path": "sound.wav", "start": 0.1, "volume": 0.2},
            {"op": "add_text", "text": "Sample: '100%'", "start": 0, "end": 0.5},
            {"op": "add_subtitle", "text": "Hello", "start": 0.5, "end": 1.25},
        ]
        timeline("edit_timeline", dict(args, edits=edits))
        self.assertEqual(timeline("read_timeline", args)["duration"], 2)
        for tool, height in (("preview_timeline", 360), ("render_video", 720)):
            result = timeline(tool, dict(args, output=tool + ".mp4"))
            self.assertEqual(result["video"]["height"], height)
            self.assertEqual(result["audio"]["codec_name"], "aac")
            self.assertAlmostEqual(result["duration"], 2, delta=0.1)
        with self.assertRaises(FileExistsError):
            timeline("render_video", dict(args, output="input.mp4"))
        self.assertEqual(Path("input.mp4").read_bytes(), original)
