"""Workspace and runtime entry point for the VideoAgent distribution."""

import argparse
import os
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parent
APP = ROOT / "videoagent_package" / "app"
if not APP.is_dir():
    APP = ROOT.parent

CONFIG_DIR = Path("environment/config")
CONFIG = CONFIG_DIR / "config.yml"
MODES = ("research", "light")
RESOURCES = {
    CONFIG: CONFIG_DIR / "config.example.yml",
    CONFIG_DIR / "graph.txt": CONFIG_DIR / "graph.txt",
    CONFIG_DIR / "intents.yml": CONFIG_DIR / "intents.yml",
    CONFIG_DIR / "registry.json": CONFIG_DIR / "registry.json",
    Path("requirements-runtime.txt"): Path("requirements-runtime.txt"),
}


def init_workspace(workspace: Path, mode: str | None = None) -> None:
    for relative_path, source in RESOURCES.items():
        destination = workspace / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        data = (APP / source).read_bytes()
        if relative_path == CONFIG and mode:
            settings = yaml.safe_load(data)
            settings["mode"] = mode
            data = yaml.safe_dump(settings, sort_keys=False).encode()
        try:
            fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            if relative_path == CONFIG and mode:
                print(f"Kept existing {CONFIG}. Use 'videoagent run --mode {mode}' to override it.")
            continue
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        print(f"Created {relative_path}")


def load_config() -> dict:
    if not CONFIG.is_file():
        return {}
    try:
        settings = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    except (yaml.YAMLError, UnicodeError):
        raise ValueError(f"Invalid YAML in {CONFIG}.") from None
    if not isinstance(settings, dict):
        raise ValueError(f"Expected a mapping in {CONFIG}.")
    return settings


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="videoagent")
    parser.add_argument("--version", action="version", version=f"VideoAgent {version('videoagent')}")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup-pi", help="Install the pinned Light mode SDK for this user")
    scenes = commands.add_parser("scenes", help="List shot boundaries locally without an API key")
    scenes.add_argument("path", help="Video path relative to the workspace")
    scenes.add_argument("--threshold", type=float, default=10, help="Cut sensitivity: lower detects more cuts")
    scenes.add_argument("--min-duration", type=float, default=1, help="Minimum shot duration in seconds")
    scenes.add_argument("--offset", type=int, default=0, help="Number of shots to skip")
    scenes.add_argument("--limit", type=int, default=20, help="Shots per page (1-100)")
    init = commands.add_parser("init", help="Prepare the current directory as a VideoAgent workspace")
    init.add_argument("--mode", choices=MODES, help="Default for a new workspace (default: research)")
    run = commands.add_parser("run", help="Start the VideoAgent conversation")
    run.add_argument("--mode", choices=MODES, help="Override the workspace mode for this run")
    run.add_argument("--harness", choices=("pi", "chat"), help="Light: Pi agent (default) or classic chat")
    run.add_argument("--resume", action="store_true", help="Pi: resume the last session in this directory")
    run.add_argument("--allow-media", action="store_true", help="Pi: allow workspace media analysis via OpenRouter")
    run.add_argument("--video", type=Path, help="Light: allow analysis of this video with the first question")
    run.add_argument("--prompt", help="Light: ask one question and exit")
    args = parser.parse_args(argv)

    try:
        if args.command == "scenes":
            from videoagent_pi.scenes import detect_scenes

            result = detect_scenes(args.path, args.threshold, args.min_duration, args.offset, args.limit)
            status = "cached" if result["cached"] else "scanned"
            print(f'{result["path"]}: {result["total"]} shots, {result["duration"]:.3f}s ({status})')
            print(f'{"Shot":>5}  {"Start (s)":>11}  {"End (s)":>11}  Scene ID')
            for shot in result["scenes"]:
                print(f'{shot["number"]:5}  {shot["start"]:11.3f}  {shot["end"]:11.3f}  {shot["scene_id"]}')
            if result["next_offset"] is not None:
                print(f'Next page: --offset {result["next_offset"]}')
            return 0
        if args.command == "setup-pi":
            from videoagent_pi import setup

            return setup()
        if args.command == "init":
            init_workspace(Path.cwd(), args.mode)
            return 0
        settings = load_config()
        mode = args.mode or settings.get("mode", "research")
        if mode not in MODES:
            parser.error(f"Set mode to research or light in {CONFIG}.")
        if mode == "light":
            defaults = yaml.safe_load((APP / RESOURCES[CONFIG]).read_bytes())["models"]
            overrides = settings.get("models", {})
            if not isinstance(overrides, dict):
                parser.error(f"Expected a models mapping in {CONFIG}.")
            models = {key: overrides.get(key, value) for key, value in defaults.items()}
            provider = settings.get("provider")
            if provider is not None and not isinstance(provider, dict):
                parser.error(f"Expected a provider mapping in {CONFIG}.")
            harness = args.harness or settings.get("harness", "pi")
            if harness == "pi":
                from videoagent_pi import run_pi

                return run_pi(models, args, provider)
            if harness != "chat" or args.resume or args.allow_media:
                parser.error("Choose pi or chat. --resume and --allow-media require pi.")
            from videoagent_light import run_light

            return run_light(models, args.video, args.prompt, provider)
        if args.video is not None or args.prompt is not None or args.resume or args.allow_media or args.harness:
            parser.error("Light options require --mode light.")
        missing = [str(path) for path in RESOURCES if path != Path("requirements-runtime.txt") and not path.is_file()]
        if missing:
            parser.exit(1, f"videoagent: missing {', '.join(missing)}. Run 'videoagent init' first.\n")
        return subprocess.call([sys.executable, str(APP / "main.py")])
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError) as exc:
        parser.exit(1, f"videoagent: {exc}\n")
