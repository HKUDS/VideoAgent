"""Frame sampling shared by vision tools and video indexing."""

import base64
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .workspace import ffmpeg, probe, source


def excerpt_frames(path, start, duration, count=8):
    """Evenly spaced JPEG frames of an excerpt, for endpoints that accept images but not video."""
    count = max(1, min(count, math.ceil(duration)))
    filters = f"trim=duration={duration},fps=fps={count}/{duration}:start_time=0,scale='min(768,iw)':-2"
    with TemporaryDirectory() as frames_dir:
        ffmpeg("-ss", str(start), "-t", str(duration), *source(path), "-vf", filters,
               "-frames:v", str(count), str(Path(frames_dir) / "frame-%02d.jpg"))
        return [p.read_bytes() for p in sorted(Path(frames_dir).glob("frame-*.jpg"))]


def clip_frame_content(path, question):
    """Sample the visual stream only, even if the soundtrack is longer."""
    info = probe(path)
    if not info["video"]:
        raise ValueError("No video stream found.")
    duration = float(info["video"].get("duration") or info["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Expected a positive video duration.")
    return frame_content(question, excerpt_frames(path, 0, duration), 0, duration)


def frame_content(question, frames_data, start, duration):
    if not frames_data:
        raise ValueError("No frames available in this window.")
    stamps = [round(start + duration * (i + 0.5) / len(frames_data), 2) for i in range(len(frames_data))]
    content = [{"type": "text", "text": f"{question}\n\nThese are {len(frames_data)} frames sampled in order "
                                        f"from the excerpt, at source seconds {stamps}."}]
    content += [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(d).decode("ascii")}}
                for d in frames_data]
    return content


def ask_frames(session, question, frames_data, start, duration):
    content = frame_content(question, frames_data, start, duration)
    result = session.client.chat.completions.create(
        model=session.models["video_understanding"], messages=[{"role": "user", "content": content}])
    if not result.choices or not result.choices[0].message.content:
        raise ValueError("No video analysis returned.")
    return result.choices[0].message.content
