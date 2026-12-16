"""Offline shot detection, workspace persistence and timeline integration."""

import io
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import videoagent_cli as cli
from videoagent_pi.scenes import CACHE, detect_scenes, get_scene
from videoagent_pi.worker import dispatch
from videoagent_pi.workspace import ffmpeg, files


class SceneTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        self.path = "first clip.mp4"

    def test_local_cli_and_cache_across_calls(self):
        Path(self.path).touch()
        output = io.StringIO()
        with patch.dict(os.environ, {}, clear=True), redirect_stdout(output), \
                patch("videoagent_pi.scenes.boundaries", return_value=[0, 2, 4, 6]) as scan:
            self.assertEqual(cli.main(["scenes", self.path, "--limit", "1"]), 0)
            result = detect_scenes(self.path, offset=1, limit=1)
            self.assertEqual(scan.call_count, 1)
        self.assertIn("3 shots", output.getvalue())
        self.assertIn("--offset 1", output.getvalue())
        self.assertTrue(CACHE.is_file())
        self.assertTrue(result["cached"])
        self.assertEqual(result["next_offset"], 2)
        self.assertEqual(result["scenes"][0]["number"], 2)
        self.assertEqual(files("list_files", {}), [self.path])

    def test_windows_are_not_cuts(self):
        Path(self.path).touch()
        with patch("videoagent_pi.scenes.boundaries", return_value=[0, 65]):
            result = detect_scenes(self.path)
        self.assertEqual(result["total"], 1)
        shot = result["scenes"][0]
        self.assertEqual(shot["window_count"], 3)
        detail = get_scene(self.path, shot["scene_id"], window_index=2)
        self.assertEqual(detail["window"], {"index": 2, "start": 60, "end": 65})
        self.assertEqual(detail["clip"], {"path": self.path, "start": 0, "end": 65})
        self.assertIsNone(detail["previous_scene_id"])
        self.assertIsNone(detail["next_scene_id"])
        with self.assertRaises(ValueError):
            get_scene(self.path, shot["scene_id"], window_index=3)

    def test_invalidation_and_failed_rescan(self):
        path = Path(self.path)
        path.touch()
        with patch("videoagent_pi.scenes.boundaries", return_value=[0, 1, 3]):
            initial = detect_scenes(path)["scenes"][0]["scene_id"]
        with patch("videoagent_pi.scenes.boundaries", side_effect=ValueError("decode failed")):
            with self.assertRaisesRegex(ValueError, "decode failed"):
                detect_scenes(path, threshold=15)
        self.assertEqual(get_scene(path, initial)["end"], 1)
        with patch("videoagent_pi.scenes.boundaries", return_value=[0, 3]):
            updated = detect_scenes(path, min_duration=2)
            self.assertFalse(updated["cached"])
            with self.assertRaises(ValueError):
                get_scene(path, initial)
            path.write_bytes(b"modified")
            with self.assertRaises(ValueError):
                get_scene(path, updated["scenes"][0]["scene_id"])
            self.assertFalse(detect_scenes(path, min_duration=2)["cached"])

    def test_source_binding_and_workspace_checks(self):
        Path(self.path).touch()
        Path("other.mp4").touch()
        Path("alias.mp4").symlink_to("other.mp4")
        with patch("videoagent_pi.scenes.boundaries", return_value=[0, 5]):
            scene = detect_scenes(self.path)["scenes"][0]
            for path in ("other.mp4", "../other.mp4", "alias.mp4", ".private.mp4"):
                with self.assertRaises(ValueError):
                    dispatch("get_scene", {"path": path, "scene_id": scene["scene_id"], "include_frames": True})
        for args in ({"threshold": 0}, {"threshold": float("nan")}, {"min_duration": -1},
                     {"limit": 101}, {"offset": -1}):
            with self.assertRaises(ValueError):
                detect_scenes(self.path, **args)

    def test_cache_cannot_follow_symlinks(self):
        Path(self.path).touch()
        Path(".videoagent").symlink_to(Path.cwd().parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            detect_scenes(self.path)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_low_frame_rate_last_shot(self):
        ffmpeg("-f", "lavfi", "-i", "color=black:d=2:size=160x90:r=1[a];"
               "color=white:d=2:size=160x90:r=1[b];[a][b]concat=n=2:v=1:a=0",
               "-c:v", "libx264", "-threads", "2", self.path)
        shots = detect_scenes(self.path)["scenes"]
        self.assertEqual(len(shots), 2)
        samples = []
        for shot in shots:
            content = dispatch("get_scene", {"path": self.path, "scene_id": shot["scene_id"], "include_frames": True})
            samples.append({c["data"] for c in content if c["type"] == "image"})
        self.assertTrue(all(samples))
        self.assertTrue(samples[0].isdisjoint(samples[1]))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_cuts_to_preview(self):
        ffmpeg("-f", "lavfi", "-i", "color=black:d=2:size=160x90:r=24[a];"
               "color=white:d=1:size=160x90:r=24[b];color=black:d=2:size=160x90:r=24[c];"
               "[a][b][c]concat=n=3:v=1:a=0", "-c:v", "libx264", "-threads", "2", self.path)
        original = Path(self.path).read_bytes()
        result = json.loads(dispatch("detect_scenes", {"path": self.path})[0]["text"])
        shots = result["scenes"]
        self.assertEqual([(s["start"], s["end"]) for s in shots], [(0, 2), (2, 3), (3, 5)])
        args = {"path": self.path, "scene_id": shots[1]["scene_id"]}
        self.assertEqual(len(dispatch("get_scene", args)), 1)
        content = dispatch("get_scene", {**args, "include_frames": True})
        self.assertEqual(sum(c["type"] == "image" for c in content), 3)
        detail = json.loads(content[0]["text"])
        self.assertEqual(detail["previous_scene_id"], shots[0]["scene_id"])
        self.assertEqual(detail["next_scene_id"], shots[2]["scene_id"])
        dispatch("create_timeline", {"path": "test.timeline", "clips": [detail["clip"]]})
        preview = dispatch("preview_timeline", {"path": "test.timeline", "output": "clip.mp4"})
        self.assertAlmostEqual(json.loads(preview[0]["text"])["duration"], 1, delta=0.1)
        self.assertEqual(detect_scenes("clip.mp4")["total"], 1)
        self.assertEqual(Path(self.path).read_bytes(), original)
