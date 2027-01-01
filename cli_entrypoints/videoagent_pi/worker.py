"""One JSON request per subprocess. Pi owns the conversation, Python owns media I/O."""

import base64
import json
import math
import os
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from .vision import ask_frames, excerpt_frames
from .workspace import AUDIO, IMAGE, VIDEO, ffmpeg, files, local, probe, source


def text(value):
    return [{"type": "text", "text": value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)}]


def image(data):
    if not data or len(data) > 4 * 1024**2:
        raise ValueError("Cannot extract a frame at this position.")
    return {"type": "image", "mimeType": "image/jpeg", "data": base64.b64encode(data).decode("ascii")}


def scene_frames(scene):
    window = scene["window"]
    duration = window["end"] - window["start"]
    # Trim before resampling: an individual seek near a cut can land in the next shot.
    count = 3 if duration >= 1 else 1
    filters = f"trim=duration={duration},fps=fps={count}/{duration}:start_time=0,scale='min(640,iw)':-2"
    with TemporaryDirectory() as tmp:
        ffmpeg("-ss", str(window["start"]), "-t", str(duration), "-threads", "2",
               *source(local(scene["path"], VIDEO)), "-vf", filters, "-frames:v", str(count),
               "-threads", "2", str(Path(tmp) / "frame-%d.jpg"))
        samples = [image(path.read_bytes()) for path in sorted(Path(tmp).glob("frame-*.jpg"))]
    if not samples:
        raise ValueError("No frames available in this window.")
    return samples


def contact_sheet(path, video, duration):
    # A longer soundtrack or a seek past the last frame leaves xstack without a cell.
    duration = float(video.get("duration") or duration)
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("No playable video duration.")
    try:
        interval = 1 / Fraction(video.get("r_frame_rate", "0"))
    except (ValueError, ZeroDivisionError):
        interval = 0
    last = max(0, math.floor((duration - interval) * 1000) / 1000)
    times = [min(round(i * duration / 9, 3), last) for i in range(9)]

    # Seek independently and keep only one frame per input, even on long videos.
    inputs = [arg for at in times for arg in ("-ss", str(at), "-threads", "1", *source(path))]
    cells = ";".join(f"[{i}:v:0]trim=end_frame=1,setpts=PTS-STARTPTS,"
                     "scale=320:180:force_original_aspect_ratio=decrease,"
                     f"pad=320:180:(ow-iw)/2:(oh-ih)/2,setsar=1[c{i}]" for i in range(9))
    layout = "|".join(f"{x * 320}_{y * 180}" for y in range(3) for x in range(3))
    graph = cells + ";" + "".join(f"[c{i}]" for i in range(9)) + f"xstack=inputs=9:layout={layout}"
    data = ffmpeg(*inputs, "-filter_complex", graph, "-frames:v", "1", "-f", "image2pipe",
                  "-vcodec", "mjpeg", "pipe:1")
    return [*text(f"{path} grid, row-major sample times in seconds: {times}"), image(data)]


def frames(name, args):
    path = local(args["path"], IMAGE if name == "view_image" else VIDEO)
    seek = []
    description = str(path)
    filters = "scale='min(960,iw)':-2"
    if name != "view_image":
        info = probe(path)
        duration = info["duration"]
        if name == "view_contact_sheet":
            if not info["video"]:
                raise ValueError("The file has no video stream.")
            return contact_sheet(path, info["video"], duration)
        if duration <= 0:
            raise ValueError("No playable video duration.")
        if not 0 <= args["at"] < duration:
            raise ValueError("Frame timestamp outside video.")
        seek = ["-ss", str(args["at"])]
        description += f' at {args["at"]}s'
    data = ffmpeg(*seek, *source(path), "-vf", filters, "-frames:v", "1", "-f", "image2pipe",
                  "-vcodec", "mjpeg", "pipe:1")
    return [*text(description), image(data)]


def provider_options():
    return json.loads(os.environ.get("VA_PROVIDER") or "{}")


def loudness(wav):
    """Integrated loudness and level range of an excerpt, from FFmpeg's ebur128 summary."""
    report = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(wav),
                             "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, timeout=120).stderr
    lines = [line.strip() for line in report.splitlines()[-12:] if line.strip().startswith(("I:", "LRA:"))]
    return "; ".join(lines) or "unavailable"


def analyze(session, name, args, tmp):
    if name == "generate_speech":
        return text({"saved": session.speak(args["text"]).name})
    video = name == "view_video"
    path = local(args["path"], VIDEO if video else VIDEO | AUDIO)
    start = args.get("start", 0)
    duration = args.get("duration", 30)
    if not math.isfinite(start) or start < 0 or not 0 < duration <= 30:
        raise ValueError("Use a non-negative start and duration up to 30 seconds.")
    common = ["-ss", str(start), *source(path), "-t", str(duration)]
    if video and provider_options().get("video_input") == "frames":
        return text(ask_frames(session, args["question"], excerpt_frames(path, start, duration), start, duration))
    if video:
        output = tmp / "excerpt.mp4"
        ffmpeg(*common, "-vf", "fps=12,scale='min(iw,768)':-2", "-pix_fmt", "yuv420p", "-c:v", "libx264",
               "-preset", "veryfast", "-threads", "2", "-crf", "26", "-c:a", "aac", str(output))
        return text(session.ask(args["question"], output))
    output = tmp / "excerpt.wav"
    ffmpeg(*common, "-vn", "-ac", "1", "-ar", "16000", str(output))
    if name == "transcribe":
        return text(session.transcribe(output))
    if provider_options().get("audio_input") is False:
        # The endpoint cannot hear audio: report what can be measured locally instead of guessing.
        try:
            speech = session.transcribe(output)
        except ValueError as exc:
            speech = f"(no transcript: {exc})"
        return text({"note": "This endpoint has no audio understanding; music, mood and sound effects were not analyzed.",
                     "question": args["question"], "transcript": speech, "loudness": loudness(output)})
    audio = base64.b64encode(output.read_bytes()).decode("ascii")
    result = session.client.chat.completions.create(
        model=session.models["video_understanding"],
        messages=[{"role": "user", "content": [
            {"type": "text", "text": args["question"]},
            {"type": "input_audio", "input_audio": {"data": audio, "format": "wav"}},
        ]}],
    )
    if not result.choices or not result.choices[0].message.content:
        raise ValueError("No audio analysis returned.")
    return text(result.choices[0].message.content)


def dispatch(name, args):
    if name in ("list_files", "read_file", "write_file", "edit_file"):
        return text(files(name, args))
    if name == "inspect_media":
        return text(probe(local(args["path"], VIDEO | IMAGE | AUDIO)))
    if name == "search_transcript":
        from .memory import search_transcript

        return text(search_transcript(**args))
    if name in ("detect_scenes", "get_scene"):
        from .scenes import detect_scenes, get_scene

        if name == "detect_scenes":
            return text(detect_scenes(**args))
        scene = get_scene(args["path"], args["scene_id"], args.get("window_index", 0))
        content = text(scene)
        if args.get("include_frames"):
            content.extend(scene_frames(scene))
        return content
    if name in ("view_frame", "view_image", "view_contact_sheet"):
        return frames(name, args)
    if name == "find_similar_shots" and args.get("mode") == "visual":
        from .retrieval import find_similar_shots

        return text(find_similar_shots(None, **args))
    if name in ("view_video", "listen_audio", "transcribe", "generate_speech", "index_video",
                "search_video", "find_similar_shots"):
        from videoagent_light import APIError, BASE_URL, LightSession, OpenAI, error_message

        api_key = os.environ.get("VA_API_KEY") or os.environ["OPENROUTER_API_KEY"]
        with OpenAI(api_key=api_key, base_url=os.environ.get("VA_BASE_URL") or BASE_URL,
                    timeout=120, max_retries=0) as client, TemporaryDirectory() as tmp:
            session = LightSession(client, json.loads(os.environ["VA_MODELS"]))
            try:
                if name in ("search_video", "find_similar_shots"):
                    from .retrieval import find_similar_shots, search_video

                    search = search_video if name == "search_video" else find_similar_shots
                    return text(search(session, **args))
                if name == "index_video":
                    from .memory import index_video

                    return text(index_video(session, args["path"], args.get("mode", "all"),
                                            max_parts=6, deadline=monotonic() + 170))
                return analyze(session, name, args, Path(tmp))
            except APIError as exc:
                raise ValueError(error_message(exc)) from None
    if name in ("create_timeline", "read_timeline", "edit_timeline", "preview_timeline", "render_video"):
        from .timeline import timeline

        return text(timeline(name, args))
    raise ValueError("Unknown VideoAgent tool.")


if __name__ == "__main__":
    try:
        print(json.dumps({"content": dispatch(**json.load(sys.stdin))}))
    except KeyError as exc:
        print(json.dumps({"error": f"Missing required field: {exc}. Check the operation parameters."}))
    except (ValueError, OSError, IndexError, TypeError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"error": str(exc)[:900]}))
