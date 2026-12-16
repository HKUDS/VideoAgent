"""Workspace-relative files and bounded FFmpeg subprocesses for Pi tools."""

import json
import os
import subprocess
import tempfile
from pathlib import Path

TEXT = {".md", ".txt", ".srt", ".vtt", ".csv", ".json"}
VIDEO = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}
AUDIO = {".wav", ".m4a", ".mp3", ".aac", ".flac", ".ogg"}
IMAGE = {".png", ".jpg", ".jpeg", ".webp"}
MAX_TEXT = 64_000


def local(name, suffixes=None):
    path = Path(name)
    if path.is_absolute() or ".." in path.parts or any(part.startswith(".") for part in path.parts):
        raise ValueError("Use a relative path in the current workspace (no hidden files).")
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Symlinks are not supported.")
    if any(p.lower() in {"config", "configs", "node_modules", "__pycache__"} for p in path.parts):
        raise ValueError("Configuration and dependency directories are private.")
    if suffixes and path.suffix.lower() not in suffixes:
        raise ValueError(f"Unsupported file type: expected {sorted(suffixes)}")
    if path.exists() and not (path.is_file() or path.is_dir()):
        raise ValueError("Not a regular file or directory.")
    return path


def save(path, text, *, replace=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        new = Path(tmp) / "content"
        new.write_text(text, encoding="utf-8")
        if replace:
            os.replace(new, path)
        else:
            os.link(new, path)


def files(tool, args):
    name = args.get("path", ".")
    if tool == "list_files":
        entries = []
        for entry in sorted(local(name).iterdir()):
            try:
                local(entry)
            except ValueError:
                continue
            if entry.is_dir() or entry.suffix.lower() in VIDEO | AUDIO | IMAGE | TEXT | {".timeline"}:
                entries.append(str(entry) + ("/" if entry.is_dir() else ""))
            if len(entries) >= 200:
                break
        return entries
    path = local(name, TEXT)
    if tool == "write_file":
        text = args["text"]
    else:
        if path.stat().st_size > MAX_TEXT:
            raise ValueError("Text file exceeds 64 KB.")
        text = path.read_text(encoding="utf-8")
        if tool == "read_file":
            return text
        if not args["old"] or text.count(args["old"]) != 1:
            raise ValueError("Match exactly one non-empty passage.")
        text = text.replace(args["old"], args["new"], 1)
    if len(text.encode()) > MAX_TEXT:
        raise ValueError("Text file exceeds 64 KB.")
    save(path, text, replace=tool == "edit_file")
    return {"saved": str(path)}


def run(command, *, cwd=None, timeout=90):
    env = {k: v for k, v in os.environ.items() if k not in {"OPENROUTER_API_KEY", "FFREPORT"}}
    result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True,
                            timeout=timeout, cwd=cwd, env=env)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace")[-700:] or "Media command failed")
    return result.stdout


def source(path):
    # Don't let an uploaded playlist cause nested HTTP or arbitrary file reads.
    return ["-protocol_whitelist", "file", "-format_whitelist",
            "mov,matroska,webm,mp3,wav,aac,flac,ogg,image2,jpeg_pipe,png_pipe,webp_pipe",
            "-i", str(path.absolute())]


def probe(path):
    data = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
                           "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,duration",
                           "-of", "json", *source(path)]))
    streams = data.get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    return {"path": str(path), "duration": float(data.get("format", {}).get("duration", 0)),
            "size": path.stat().st_size, "video": video, "audio": audio}


def ffmpeg(*args, **kwargs):
    return run(["ffmpeg", "-nostdin", "-v", "error", "-filter_complex_threads", "2",
                "-filter_threads", "2", *args], **kwargs)
