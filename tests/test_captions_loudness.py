"""Caption wrapping and loudness normalisation of exports."""

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from videoagent_pi.timeline import timeline, wrap
from videoagent_pi.workspace import ffmpeg


class Wrap(unittest.TestCase):
    def test_fits_vertical_frame(self):
        text = "Essa menina aqui, ela tem uma dieta de mil calorias por dia, acredita?"
        lines = wrap(text, 1080, 60).split("\n")
        self.assertGreater(len(lines), 1)
        self.assertTrue(all(len(line) * 60 * 0.6 <= 1080 * 0.88 for line in lines))
        self.assertLess(max(map(len, lines)) - min(map(len, lines)), 12)  # balanced, no orphan word
        self.assertEqual(" ".join(lines), text)

    def test_short_text_untouched(self):
        self.assertEqual(wrap("  É   doceinho. ", 1080, 60), "É doceinho.")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class Loudness(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        # Quiet tone with a hot burst: low integrated loudness and a peak that would clip if just gained up.
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24", "-f", "lavfi",
               "-i", "sine=frequency=330:sample_rate=48000", "-t", "6",
               "-af", "volume='if(between(t,2,2.2),1.4,0.05)':eval=frame",
               "-c:v", "libx264", "-c:a", "aac", "-b:a", "192k", "quiet.mp4")

    def test_measured_without_target(self):
        timeline("create_timeline", {"path": "a.timeline", "clips": [{"path": "quiet.mp4"}]})
        result = timeline("preview_timeline", {"path": "a.timeline", "output": "a.mp4"})
        self.assertLess(result["loudness"]["integrated_lufs"], -20)

    def test_normalised_to_target_under_ceiling(self):
        args = {"path": "n.timeline"}
        timeline("create_timeline", dict(args, clips=[{"path": "quiet.mp4"}], loudness=-14))
        timeline("edit_timeline", dict(args, edits=[
            {"op": "add_subtitle", "text": "Uma legenda comprida que precisa quebrar em mais de uma linha", "start": 0, "end": 2}]))
        result = timeline("render_video", dict(args, output="n.mp4"))
        self.assertAlmostEqual(result["loudness"]["integrated_lufs"], -14, delta=1.5)
        self.assertLessEqual(result["loudness"]["true_peak_dbtp"], -0.9)
        self.assertAlmostEqual(result["duration"], 6, delta=0.15)
        timeline("edit_timeline", dict(args, edits=[{"op": "set_loudness"}]))
        self.assertNotIn("loudness", timeline("read_timeline", args))
        with self.assertRaises(ValueError):
            timeline("edit_timeline", dict(args, edits=[{"op": "set_loudness", "loudness": 3}]))




@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class ClippedSource(unittest.TestCase):
    def test_true_peak_holds_after_aac(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.addCleanup(os.chdir, Path.cwd())
            os.chdir(tmp)
            # A square-ish, hard-clipped tone: the case where AAC overshoots a sample-peak limiter.
            ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24", "-f", "lavfi",
                   "-i", "sine=frequency=220:sample_rate=48000", "-t", "4",
                   "-af", "volume=8,alimiter=limit=1:level=false,aformat=sample_fmts=s16",
                   "-c:v", "libx264", "-c:a", "pcm_s16le", "clipped.mov")
            args = {"path": "c.timeline"}
            timeline("create_timeline", dict(args, clips=[{"path": "clipped.mov"}], loudness=-14))
            result = timeline("render_video", dict(args, output="c.mp4"))
            self.assertLessEqual(result["loudness"]["true_peak_dbtp"], -0.9)


if __name__ == "__main__":
    unittest.main()
