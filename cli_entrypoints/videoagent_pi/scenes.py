"""Local shot boundaries in source seconds, shared by the CLI and Pi."""

import hashlib
import math
import sqlite3
import subprocess
from contextlib import closing, contextmanager
from pathlib import Path

from .workspace import VIDEO, ffmpeg, local, probe, source


CACHE = Path(".videoagent/memory/index.sqlite")
WINDOW_SECONDS = 30


@contextmanager
def database():
    for directory in (CACHE.parent.parent, CACHE.parent):
        if directory.is_symlink():
            raise ValueError("Video memory must stay in this workspace.")
        directory.mkdir(mode=0o700, exist_ok=True)
    for suffix in ("", "-journal", "-shm", "-wal"):
        path = CACHE.with_name(CACHE.name + suffix)
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError("Invalid video memory path.")
    try:
        with closing(sqlite3.connect(CACHE)) as db:
            db.row_factory = sqlite3.Row
            db.executescript("""
                PRAGMA foreign_keys = ON;
                PRAGMA trusted_schema = OFF;
                CREATE TABLE IF NOT EXISTS videos (
                    path TEXT PRIMARY KEY, fingerprint TEXT NOT NULL,
                    scan TEXT UNIQUE NOT NULL, duration REAL NOT NULL, total INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS scenes (
                    scan TEXT NOT NULL REFERENCES videos(scan) ON DELETE CASCADE,
                    number INTEGER NOT NULL, start REAL NOT NULL, end REAL NOT NULL,
                    PRIMARY KEY(scan, number)
                );
            """)
            yield db
    except sqlite3.Error as exc:
        raise ValueError(f"Cannot access video memory: {exc}") from None


def fingerprint(path):
    if not path.is_file():
        raise ValueError("Select an existing workspace video.")
    stat = path.stat()
    return f"{stat.st_dev}:{stat.st_ino}:{stat.st_size}:{stat.st_mtime_ns}:{stat.st_ctime_ns}"


def boundaries(path, threshold, min_duration):
    info = probe(path)
    if not info["video"]:
        raise ValueError("The file has no video stream.")
    duration = float(info["video"].get("duration", info["duration"]))
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Unknown video duration.")
    # Keep the original frame rate and timestamps. Only cut metadata reaches stdout.
    filters = ("setpts=PTS-STARTPTS,scale='min(iw,320)':-2,"
               f"scdet=threshold={threshold}:sc_pass=1,metadata=mode=print:key=lavfi.scd.time:file=-")
    try:
        data = ffmpeg("-threads", "2", *source(path), "-map", "0:v:0", "-vf", filters,
                      "-an", "-f", "null", "-", timeout=300)
    except subprocess.TimeoutExpired:
        raise ValueError("Scene detection exceeded five minutes. Try a shorter clip.") from None
    times = [0.0]
    for line in data.splitlines():
        if line.startswith(b"lavfi.scd.time="):
            cut = float(line.partition(b"=")[2])
            if cut - times[-1] >= min_duration and duration - cut >= min_duration:
                times.append(cut)
    return [*times, duration]


def scene_info(scan, row):
    start, end = row["start"], row["end"]
    return {"scene_id": f'{scan}-{row["number"]}', "number": row["number"],
            "start": start, "end": end, "duration": round(end - start, 6),
            "window_count": math.ceil((end - start) / WINDOW_SECONDS)}


def detect_scenes(path, threshold=10.0, min_duration=1.0, offset=0, limit=20):
    video = local(path, VIDEO)
    threshold, min_duration = float(threshold), float(min_duration)
    if not 0 < threshold <= 100 or not math.isfinite(min_duration) or min_duration <= 0:
        raise ValueError("Use a threshold in (0, 100] and a positive min_duration in seconds.")
    if type(offset) is not int or not 0 <= offset < 2**63 or type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("Use a non-negative offset and limit between 1 and 100.")
    stamp = fingerprint(video)
    key = f"scdet-v1:{video}:{stamp}:{threshold}:{min_duration}"
    scan = hashlib.sha256(key.encode()).hexdigest()[:16]
    with database() as db:
        record = db.execute("SELECT * FROM videos WHERE scan=?", (scan,)).fetchone()
        if record:
            total, duration = record["total"], record["duration"]
        else:
            times = boundaries(video, threshold, min_duration)
            total, duration = len(times) - 1, times[-1]
            if fingerprint(video) != stamp:
                raise ValueError("Video changed during detection. Run detect_scenes again.")
            # Replace a previous scan only after a successful decode, in one transaction.
            with db:
                db.execute("DELETE FROM videos WHERE path=?", (str(video),))
                db.execute("INSERT INTO videos(path, fingerprint, scan, duration, total) VALUES (?,?,?,?,?)",
                           (str(video), stamp, scan, duration, total))
                db.executemany("INSERT INTO scenes(scan, number, start, end) VALUES (?,?,?,?)",
                               ((scan, i, times[i - 1], times[i]) for i in range(1, len(times))))
        rows = db.execute("SELECT * FROM scenes WHERE scan=? ORDER BY number LIMIT ? OFFSET ?",
                          (scan, limit, offset)).fetchall()
    return {"path": str(video), "duration": duration,
            "cached": bool(record), "total": total, "scenes": [scene_info(scan, row) for row in rows],
            "next_offset": offset + limit if offset + limit < total else None}


def get_scene(path, scene_id, window_index=0):
    video = local(path, VIDEO)
    scan, _, number = scene_id.rpartition("-")
    if not number.isdecimal() or len(number) > 12:
        raise ValueError("Use a scene_id returned by detect_scenes.")
    with database() as db:
        row = db.execute("""
            SELECT * FROM videos JOIN scenes USING(scan)
            WHERE path=? AND scan=? AND number=?
        """, (str(video), scan, int(number))).fetchone()
    if not row or row["fingerprint"] != fingerprint(video):
        raise ValueError("Unknown or stale scene. Run detect_scenes on this video again.")
    scene = scene_info(scan, row)
    if type(window_index) is not int or not 0 <= window_index < scene["window_count"]:
        raise ValueError("Window index outside scene (zero-based).")
    start = row["start"] + window_index * WINDOW_SECONDS
    end = min(start + WINDOW_SECONDS, row["end"])
    i = row["number"]
    return {**scene, "path": str(video),
            "previous_scene_id": f"{scan}-{i - 1}" if i > 1 else None,
            "next_scene_id": f"{scan}-{i + 1}" if i < row["total"] else None,
            "window": {"index": window_index, "start": start, "end": end},
            "clip": {"path": str(video), "start": row["start"], "end": row["end"]}}
