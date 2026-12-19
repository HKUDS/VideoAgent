"""Launch the isolated Pi SDK without installing Node dependencies in the workspace."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from .workspace import VIDEO, local

ROOT = Path(__file__).resolve().parent
LOCK = ROOT / "package-lock.json"
SDK = Path.home() / ".cache" / "videoagent" / "pi" / hashlib.sha256(LOCK.read_bytes()).hexdigest()[:16]


def check_node():
    if not shutil.which("node") or subprocess.call(
        ["node", "-e", "const [major,minor]=process.versions.node.split('.').map(Number);"
         "process.exit(major>22 || major===22 && minor>=19 ? 0 : 1)"]
    ):
        raise ValueError("Pi requires Node.js >=22.19. Use --harness chat for Python-only mode.")


def setup():
    check_node()
    if SDK.is_dir():
        print("Pi SDK already installed.")
        return 0
    SDK.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    with TemporaryDirectory(dir=SDK.parent) as tmp:
        for name in ("package.json", "package-lock.json"):
            shutil.copyfile(ROOT / name, Path(tmp) / name)
        env = os.environ.copy()
        env.pop("OPENROUTER_API_KEY", None)
        result = subprocess.call(["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=tmp, env=env)
        if result:
            return result
        Path(tmp).rename(SDK)
    return 0


def run_pi(models, args, provider=None):
    from videoagent_light import endpoint

    base_url, api_key = endpoint(provider)
    if any(not isinstance(value, str) or not value.strip() for value in models.values()):
        raise ValueError("Expected non-empty model names and voice in the workspace config.")
    if args.prompt is not None and not args.prompt.strip():
        raise ValueError("Enter a non-empty prompt.")
    if args.video:
        video = args.video.relative_to(Path.cwd()) if args.video.is_absolute() else args.video
        if not local(video, VIDEO).is_file():
            raise ValueError("Choose a video in the current workspace.")
    if not SDK.is_dir():
        raise ValueError("Run 'videoagent setup-pi' first, or use --harness chat for Python-only mode.")
    check_node()
    env = dict(os.environ, VA_PYTHON=sys.executable, VA_PI_DIR=str(SDK), VA_MODELS=json.dumps(models),
               VA_BASE_URL=base_url, VA_API_KEY=api_key,
               VA_PROVIDER=json.dumps({k: v for k, v in (provider or {}).items() if k != "api_key"}),
               VA_OPTIONS=json.dumps({"video": str(video) if args.video else None, "prompt": args.prompt,
                                      "resume": args.resume, "allowMedia": args.allow_media}))
    return subprocess.call(["node", str(ROOT / "harness.mjs")], env=env)
