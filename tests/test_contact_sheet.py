"""view_contact_sheet seeks per sample, so long videos stay fast."""

import base64
import io
import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from videoagent_pi.worker import dispatch
from videoagent_pi.workspace import ffmpeg, probe


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class ContactSheet(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)

    def test_long_video_grid(self):
        # 20 minutes at 2 fps with sparse keyframes: cheap to make, slow to decode end to end.
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=2", "-t", "1200", "-g", "120",
               "-c:v", "libx264", "-preset", "ultrafast", "long.mp4")
        started = time.monotonic()
        result = dispatch("view_contact_sheet", {"path": "long.mp4"})
        self.assertLess(time.monotonic() - started, 30)
        self.assertIn("[0.0, 133.3", result[0]["text"])
        Path("sheet.jpg").write_bytes(base64.b64decode(result[1]["data"]))
        sheet = probe(Path("sheet.jpg"))["video"]
        self.assertEqual((sheet["width"], sheet["height"]), (960, 540))

    def test_portrait_cells_are_padded(self):
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=180x320:rate=24", "-t", "3", "-c:v", "libx264", "tall.mp4")
        sheet = dispatch("view_contact_sheet", {"path": "tall.mp4"})[1]
        Path("tall.jpg").write_bytes(base64.b64decode(sheet["data"]))
        video = probe(Path("tall.jpg"))["video"]
        self.assertEqual((video["width"], video["height"]), (960, 540))


if __name__ == "__main__":
    unittest.main()
