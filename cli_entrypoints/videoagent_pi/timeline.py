"""Non-destructive edits in source seconds; overlays and music in output seconds."""

import json
import os
import re
import subprocess
import textwrap
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .workspace import AUDIO, VIDEO, ffmpeg, local, probe, save, source


class Item(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, validate_assignment=True)


class Crop(Item):
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    width: int = Field(ge=2)
    height: int = Field(ge=2)


class Clip(Item):
    path: str
    start: float = Field(0, ge=0)
    end: float = Field(gt=0)
    speed: float = Field(1, ge=0.5, le=2)
    volume: float = Field(1, ge=0, le=2)
    crop: Crop | None = None
    transition: float = Field(0, ge=0)

    @property
    def duration(self):
        return (self.end - self.start) / self.speed


class Caption(Item):
    text: str = Field(min_length=1, max_length=500)
    kind: Literal["add_text", "add_subtitle"]
    start: float = Field(ge=0)
    end: float = Field(gt=0)


class Track(Item):
    path: str
    start: float = Field(0, ge=0)
    volume: float = Field(1, ge=0, le=2)


# Output frame per aspect: (export, preview). 16:9 keeps the original 720p/360p; vertical and
# square exports use the 1080-wide sizes that Shorts, Reels and TikTok expect.
SIZES = {"16:9": ((1280, 720), (640, 360)), "9:16": ((1080, 1920), (360, 640)), "1:1": ((1080, 1080), (480, 480))}


class Timeline(Item):
    aspect: Literal["16:9", "9:16", "1:1"] = "16:9"
    clips: list[Clip] = Field(min_length=1, max_length=64)
    # Integrated loudness target in LUFS for exports (e.g. -14 for social video); None keeps source levels.
    loudness: float | None = Field(None, ge=-30, le=-5)
    captions: list[Caption] = Field(default_factory=list, max_length=100)
    audio: list[Track] = Field(default_factory=list, max_length=8)

    @property
    def duration(self):
        return sum(c.duration - c.transition for c in self.clips)

    def validate_sources(self, info):
        overlap = 0
        for clip in self.clips:
            metadata = info(clip.path)
            video = metadata["video"]
            if not video or clip.end > metadata["duration"] + 0.001:
                raise ValueError("Check source duration: " + clip.path)
            if clip.duration < overlap + clip.transition + 1 / 24:
                raise ValueError("Clip is too short for the trim or overlapping transitions.")
            overlap = clip.transition
            crop = clip.crop
            if crop and (crop.x + crop.width > video["width"] or crop.y + crop.height > video["height"]):
                raise ValueError("Crop extends outside the frame.")
        if overlap:
            raise ValueError("A transition needs a following clip.")
        for caption in self.captions:
            if not caption.start < caption.end <= self.duration + 0.001:
                raise ValueError("Caption outside timeline.")
        for track in self.audio:
            if track.start >= self.duration or not probe(local(track.path, AUDIO))["audio"]:
                raise ValueError("Invalid audio track or position.")


def index(value, length):
    if type(value) is not int or not 0 <= value < length:
        raise ValueError("Clip index out of range (zero-based).")
    return value


def apply_edit(plan, edit, make_clip):
    op = edit["op"]
    clips = plan.clips
    if op == "set_aspect":
        plan.aspect = edit["aspect"]
    elif op == "set_loudness":
        plan.loudness = edit.get("loudness")
    elif op in ("add_text", "add_subtitle"):
        plan.captions.append(Caption(kind=op, text=edit["text"], start=edit["start"], end=edit["end"]))
    elif op == "add_audio":
        plan.audio.append(Track(path=edit["path"], start=edit.get("start", 0), volume=edit.get("volume", 1)))
    elif op == "insert_clip":
        i = index(edit.get("index", len(clips)), len(clips) + 1)
        clips.insert(i, make_clip(edit))
    else:
        i = index(edit["index"], len(clips))
        clip = clips[i]
        if op == "remove_clip":
            clips.pop(i)
        elif op == "move_clip":
            clips.insert(index(edit["to"], len(clips)), clips.pop(i))
        elif op == "trim_clip":
            clip.start, clip.end = edit.get("start", clip.start), edit.get("end", clip.end)
        elif op == "split_clip":
            if not clip.start < edit["at"] < clip.end:
                raise ValueError("Split timestamp must lie inside the clip.")
            right = clip.model_copy()
            right.start = clip.end = edit["at"]
            clip.transition = 0
            clips.insert(i + 1, right)
        elif op == "adjust_volume":
            clip.volume = edit["volume"]
        elif op == "change_speed":
            clip.speed = edit["speed"]
        elif op == "crop":
            clip.crop = Crop(**{key: edit[key] for key in ("x", "y", "width", "height")})
        elif op == "add_transition":
            clip.transition = edit["duration"]
        else:
            raise ValueError(f"Unsupported operation: {op}")


def timeline(name, args):
    path = local(args["path"], {".timeline"})
    metadata = {}

    def info(name):
        if name not in metadata:
            metadata[name] = probe(local(name, VIDEO))
        return metadata[name]

    def make_clip(item):
        end = item["end"] if "end" in item else info(item["path"])["duration"]
        return Clip(path=item["path"], start=item.get("start", 0), end=end)

    if name == "create_timeline":
        plan = Timeline(clips=[make_clip(item) for item in args["clips"]], aspect=args.get("aspect") or "16:9",
                        loudness=args.get("loudness"))
    else:
        if path.stat().st_size > 512_000:
            raise ValueError("Timeline exceeds 512 KB.")
        plan = Timeline.model_validate_json(path.read_bytes())
    if name == "edit_timeline":
        for edit in args["edits"]:
            apply_edit(plan, edit, make_clip)
        # Revalidate list sizes after all operations, before touching the saved plan.
        plan = Timeline.model_validate(plan.model_dump())
    if name != "read_timeline":
        plan.validate_sources(info)
    if name in ("create_timeline", "edit_timeline"):
        save(path, plan.model_dump_json(indent=2), replace=name == "edit_timeline")
    if name in ("preview_timeline", "render_video"):
        output = local(args["output"], {".mp4"})
        if output.exists():
            raise FileExistsError("Choose an unused output filename.")
        output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=output.parent) as tmp:
            rendered = render(plan, info, Path(tmp), preview=name == "preview_timeline")
            result = probe(rendered)
            if not result["video"] or not result["audio"] or abs(result["duration"] - plan.duration) > 0.15:
                raise ValueError("Export failed stream or duration verification.")
            os.link(rendered, output)
        # Measured, not assumed: lets the agent report levels with evidence.
        return {**result, "path": str(output), "loudness": loudness_report(output)}
    return {"path": str(path), "duration": plan.duration, **plan.model_dump(exclude_defaults=True)}


def wrap(text, width, size):
    """Break a caption into centred lines that fit the frame; drawtext never wraps by itself."""
    columns = max(8, int(width * 0.88 / (size * 0.6)))  # ~0.6 em per glyph in the default sans font
    text = " ".join(text.split())
    lines = textwrap.wrap(text, columns, break_long_words=True)
    # Balance the lines (same count, similar widths) so no single word is left hanging.
    for narrower in range(-(-len(text) // max(1, len(lines))), columns):
        balanced = textwrap.wrap(text, narrower, break_long_words=True)
        if len(balanced) == len(lines):
            lines = balanced
            break
    return "\n".join(lines) or text


@cache
def centred_lines():
    # text_align arrived in FFmpeg 6.1; older builds left-align multi-line captions instead of failing.
    help_text = subprocess.run(["ffmpeg", "-hide_banner", "-h", "filter=drawtext"], capture_output=True,
                               text=True, timeout=30).stdout
    return "text_align" in help_text


def loudness_report(path):
    """Integrated loudness (LUFS) and true peak (dBTP) of an export, measured with ebur128."""
    report = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
                             "-af", "ebur128=peak=true", "-f", "null", "-"],
                            capture_output=True, text=True, timeout=300).stderr
    summary = report[report.rfind("Summary:"):]
    integrated = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summary)
    peak = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", summary)
    value = lambda match: None if not match or match[1] == "-inf" else float(match[1])
    return {"integrated_lufs": value(integrated), "true_peak_dbtp": value(peak)}


def normalize(source_file, target, tmp):
    """Two-pass EBU R128 normalisation to target LUFS with a -1.5 dBTP ceiling; video is copied."""
    first = f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json"
    report = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(source_file), "-map", "0:a:0",
                             "-af", first, "-f", "null", "-"], capture_output=True, text=True, timeout=300).stderr
    measured = json.loads(report[report.rfind("{"):report.rfind("}") + 1])
    second = (f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={measured['input_i']}:"
              f"measured_TP={measured['input_tp']}:measured_LRA={measured['input_lra']}:"
              f"measured_thresh={measured['input_thresh']}:offset={measured['target_offset']}:linear=true,"
              "aresample=48000")
    output = tmp / "normalized.mp4"

    def encode(limit, name):
        ffmpeg("-y", "-i", str(source_file), "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
               "-af", f"{second},alimiter=limit={limit:.4f}:level=false", "-c:a", "aac", "-b:a", "192k",
               "-movflags", "+faststart", name, cwd=tmp, timeout=300)
        return loudness_report(tmp / name)["true_peak_dbtp"]

    # Clipped sources (flat-topped waveforms) overshoot after AAC encoding even when limited, and not
    # linearly, so search the limiter ceiling until the encoded true peak lands in [-2, -1] dBTP.
    low, high, best = 0.1, 0.84, None
    for attempt in range(6):
        limit = high if attempt == 0 else (low * high) ** 0.5
        peak = encode(limit, "attempt.mp4")
        if peak is None or peak <= -1.0:
            os.replace(tmp / "attempt.mp4", output)
            best = limit
            if peak is None or peak >= -2.0 or attempt == 0:
                break
            low = limit
        else:
            high = limit
    if best is None:  # pathological source: settle for the floor rather than ship clipping
        encode(0.1, output.name)
    return output


def render(plan, info, tmp, *, preview):
    width, height = SIZES[plan.aspect][1 if preview else 0]
    inputs, graph = [], []
    elapsed = overlap = 0
    video, audio = "[v0]", "[a0]"
    for i, clip in enumerate(plan.clips):
        inputs.extend(["-ss", str(clip.start), "-t", str(clip.end - clip.start),
                       "-threads", "2", *source(local(clip.path, VIDEO))])
        box = clip.crop
        crop = f"crop={box.width}:{box.height}:{box.x}:{box.y}," if box else ""
        graph.append(
            f"[{i}:v:0]{crop}setpts=(PTS-STARTPTS)/{clip.speed},"
            f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,"
            f"fps=24,tpad=stop_mode=clone:stop_duration=1,trim=duration={clip.duration},settb=AVTB[v{i}]"
        )
        # A stereo stream per clip keeps silent clips and crossfades in sync.
        sound = (f"[{i}:a:0]asetpts=PTS-STARTPTS,atempo={clip.speed},volume={clip.volume},apad"
                 if info(clip.path)["audio"] else "anullsrc=r=48000:cl=stereo")
        graph.append(f"{sound},aformat=sample_rates=48000:sample_fmts=fltp:channel_layouts=stereo,"
                     f"atrim=duration={clip.duration},asetpts=PTS-STARTPTS[a{i}]")
        if i:
            vjoin = f"xfade=duration={overlap}:offset={elapsed}" if overlap else "concat=n=2:v=1:a=0"
            ajoin = f"acrossfade=d={overlap}" if overlap else "concat=n=2:v=0:a=1"
            graph.append(f"{video}[v{i}]{vjoin},fps=24,settb=AVTB[video{i}]")
            graph.append(f"{audio}[a{i}]{ajoin}[audio{i}]")
            video, audio = f"[video{i}]", f"[audio{i}]"
        overlap = clip.transition
        elapsed += clip.duration - overlap

    for i, caption in enumerate(plan.captions):
        # Never interpolate user text or workspace filenames into the FFmpeg graph.
        filename = f"caption{i}.txt"
        subtitle = caption.kind == "add_subtitle"
        y = "h*0.88-th" if subtitle else "(h-th)/2"
        size = min(width, height) // (18 if subtitle else 12)
        (tmp / filename).write_text(wrap(caption.text, width, size), encoding="utf-8")
        align = ":text_align=C" if centred_lines() else ""
        graph.append(f"{video}drawtext=textfile={filename}:expansion=none:fontcolor=white:line_spacing={size // 5}{align}:"
                     f"fontsize={size}:borderw=2:x=(w-tw)/2:y={y}:"
                     f"enable='between(t,{caption.start},{caption.end})'[title{i}]")
        video = f"[title{i}]"
    for i, track in enumerate(plan.audio):
        inputs.extend(source(local(track.path, AUDIO)))
        graph.append(f"[{len(plan.clips) + i}:a:0]volume={track.volume},"
                     f"adelay={round(track.start * 1000)}:all=1[music{i}]")
        graph.append(f"{audio}[music{i}]amix=inputs=2:duration=first:normalize=0[mix{i}]")
        audio = f"[mix{i}]"
    ffmpeg(*inputs, "-filter_complex", ";".join(graph), "-map", video, "-map", audio,
           "-t", str(plan.duration), "-c:v", "libx264", "-threads", "2", "-pix_fmt", "yuv420p",
           "-preset", "veryfast" if preview else "medium", "-crf", "26" if preview else "20",
           "-c:a", "aac", "-movflags", "+faststart", "output.mp4", cwd=tmp, timeout=300)
    if plan.loudness is not None:
        return normalize(tmp / "output.mp4", plan.loudness, tmp)
    return tmp / "output.mp4"
