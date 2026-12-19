"""Vertical and square timelines for short-form delivery."""

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from videoagent_pi.timeline import timeline
from videoagent_pi.workspace import ffmpeg


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class Aspect(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=24", "-f", "lavfi", "-i", "sine",
               "-t", "2", "-c:v", "libx264", "-c:a", "aac", "wide.mp4")

    def test_default_stays_landscape(self):
        timeline("create_timeline", {"path": "a.timeline", "clips": [{"path": "wide.mp4"}]})
        self.assertNotIn("aspect", timeline("read_timeline", {"path": "a.timeline"}))
        video = timeline("preview_timeline", {"path": "a.timeline", "output": "a.mp4"})["video"]
        self.assertEqual((video["width"], video["height"]), (640, 360))

    def test_vertical_crop_and_render(self):
        args = {"path": "v.timeline"}
        timeline("create_timeline", dict(args, clips=[{"path": "wide.mp4"}], aspect="9:16"))
        timeline("edit_timeline", dict(args, edits=[
            {"op": "crop", "index": 0, "x": 218, "y": 0, "width": 202, "height": 360},
            {"op": "add_subtitle", "text": "Olá", "start": 0, "end": 1},
        ]))
        self.assertEqual(timeline("read_timeline", args)["aspect"], "9:16")
        for tool, size in (("preview_timeline", (360, 640)), ("render_video", (1080, 1920))):
            video = timeline(tool, dict(args, output=tool + ".mp4"))["video"]
            self.assertEqual((video["width"], video["height"]), size)

    def test_set_aspect_and_reject_unknown(self):
        args = {"path": "s.timeline"}
        timeline("create_timeline", dict(args, clips=[{"path": "wide.mp4"}]))
        timeline("edit_timeline", dict(args, edits=[{"op": "set_aspect", "aspect": "1:1"}]))
        self.assertEqual(timeline("read_timeline", args)["aspect"], "1:1")
        before = Path("s.timeline").read_bytes()
        with self.assertRaises(ValueError):
            timeline("edit_timeline", dict(args, edits=[{"op": "set_aspect", "aspect": "4:3"}]))
        self.assertEqual(Path("s.timeline").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
