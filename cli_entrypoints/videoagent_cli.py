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
    init = commands.add_parser("init", help="Prepare the current directory as a VideoAgent workspace")
    init.add_argument("--mode", choices=MODES, help="Default for a new workspace (default: research)")
    run = commands.add_parser("run", help="Start the VideoAgent conversation")
    run.add_argument("--mode", choices=MODES, help="Override the workspace mode for this run")
    run.add_argument("--video", type=Path, help="Light: send this local video to OpenRouter with the first question")
    run.add_argument("--prompt", help="Light: ask one question and exit")
    args = parser.parse_args(argv)

    try:
        if args.command == "init":
            init_workspace(Path.cwd(), args.mode)
            return 0
        settings = load_config()
        mode = args.mode or settings.get("mode", "research")
        if mode not in MODES:
            parser.error(f"Set mode to research or light in {CONFIG}.")
        if mode == "light":
            from videoagent_light import run_light

            defaults = yaml.safe_load((APP / RESOURCES[CONFIG]).read_bytes())["models"]
            overrides = settings.get("models", {})
            if not isinstance(overrides, dict):
                parser.error(f"Expected a models mapping in {CONFIG}.")
            return run_light({**defaults, **overrides}, args.video, args.prompt)
        if args.video is not None or args.prompt is not None:
            parser.error("--video and --prompt require --mode light.")
        missing = [str(path) for path in RESOURCES if path != Path("requirements-runtime.txt") and not path.is_file()]
        if missing:
            parser.exit(1, f"videoagent: missing {', '.join(missing)}. Run 'videoagent init' first.\n")
        return subprocess.call([sys.executable, str(APP / "main.py")])
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError) as exc:
        parser.exit(1, f"videoagent: {exc}\n")
