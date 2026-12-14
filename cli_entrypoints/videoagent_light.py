"""OpenRouter-only runtime. No Research imports or local model discovery."""

import base64
import os
import sys
from collections import deque
from pathlib import Path
from tempfile import NamedTemporaryFile

from openai import APIConnectionError, APIError, APIStatusError, OpenAI


BASE_URL = "https://openrouter.ai/api/v1"
VIDEO_TYPES = {".mp4": "video/mp4", ".webm": "video/webm"}
MAX_MEDIA_BYTES = 16 * 1024 * 1024
SYSTEM = (
    "You are VideoAgent in Light mode. Help with video analysis and editing plans. "
    "Respond in the user's language. Ground claims about footage in the attached video "
    "or prior discussion. Do not claim to have edited or exported files. "
    "If a follow-up needs new visual evidence, ask the user to attach the video again."
)
HELP = (
    "Light mode | OpenRouter\n"
    "/video PATH       Send an MP4 or WebM with the next question only\n"
    "/transcribe PATH  Send a WAV, MP3 or M4A for transcription\n"
    "/speak TEXT       Save narration as a new WAV file\n"
    "/clear            Clear chat history and any pending video\n"
    "/help             Show commands\n"
    "/exit             End the session"
)


def read_media(path: Path, extensions) -> bytes:
    if path.suffix.lower() not in extensions:
        raise ValueError(f"Expected one of: {', '.join(extensions)}.")
    if not path.is_file():
        raise ValueError(f"Not a regular file: {path}")
    with path.open("rb") as stream:
        data = stream.read(MAX_MEDIA_BYTES + 1)
    if not data or len(data) > MAX_MEDIA_BYTES:
        raise ValueError("Light mode requires a non-empty clip of at most 16 MiB. Trim the file first.")
    return data


class LightSession:
    def __init__(self, client: OpenAI, models: dict):
        self.client = client
        self.models = models
        self.history = deque(maxlen=20)

    def remember(self, prompt: str, answer: str) -> None:
        # Retain text only. Never silently upload media again on later turns.
        self.history.append({"role": "user", "content": prompt})
        self.history.append({"role": "assistant", "content": answer})

    def ask(self, prompt: str, video: Path | None = None) -> str:
        if not prompt.strip():
            raise ValueError("Enter a non-empty question.")
        model = self.models["agent"]
        content = prompt
        if video is not None:
            data = read_media(video, VIDEO_TYPES)
            mime = VIDEO_TYPES[video.suffix.lower()]
            url = f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"
            content = [{"type": "text", "text": prompt}, {"type": "video_url", "video_url": {"url": url}}]
            model = self.models["video_understanding"]
        result = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM},
                *self.history,
                {"role": "user", "content": content},
            ],
        )
        if not getattr(result, "choices", None):
            raise ValueError("OpenRouter returned no choices. Check the model and input type.")
        message = getattr(result.choices[0], "message", None)
        answer = getattr(message, "content", None)
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("OpenRouter returned an empty answer.")
        self.remember(prompt, answer)
        return answer

    def transcribe(self, path: Path) -> str:
        data = read_media(path, (".wav", ".mp3", ".m4a"))
        response = self.client.audio.transcriptions.create(
            model=self.models["transcription"], file=("audio" + path.suffix.lower(), data)
        )
        text = getattr(response, "text", None)
        if not isinstance(text, str) or not text.strip():
            raise ValueError("OpenRouter returned no transcript.")
        self.remember("Transcribe the attached audio.", text)
        return text

    def speak(self, text: str) -> Path:
        response = self.client.audio.speech.create(
            model=self.models["speech"], voice=self.models["voice"], input=text, response_format="wav"
        )
        data = response.content
        if not data.startswith(b"RIFF") or data[8:12] != b"WAVE":
            raise ValueError("OpenRouter did not return WAV audio. Check the model and voice.")
        with NamedTemporaryFile(dir=".", prefix="narration-", suffix=".wav", delete=False) as output:
            output.write(data)
            return Path(output.name)


def error_message(exc: Exception) -> str:
    # API error bodies can contain request data; never echo those to the console.
    if isinstance(exc, APIStatusError):
        return f"OpenRouter HTTP {exc.status_code}: check your API key, credits, model and input."
    if isinstance(exc, APIConnectionError):
        return "Could not connect to OpenRouter. Check your connection and retry."
    if isinstance(exc, APIError):
        return "OpenRouter request failed."
    return str(exc)


def interact(session: LightSession, video: Path | None) -> None:
    print(HELP)
    while True:
        try:
            label = f"[{video.name}] " if video else ""
            line = input(f"{label}> ").strip()
        except EOFError:
            return
        if not line:
            continue
        command, _, arg = line.partition(" ")
        arg = arg.strip()
        try:
            if command == "/exit":
                return
            if command == "/clear":
                session.history.clear()
                video = None
            elif command == "/video" and arg:
                video = Path(arg).expanduser()
            elif command == "/transcribe" and arg:
                print(session.transcribe(Path(arg).expanduser()))
            elif command == "/speak" and arg:
                print(f"Saved {session.speak(arg).name}")
            elif command.startswith("/"):
                print(HELP)
            else:
                attachment, video = video, None
                print(session.ask(line, attachment))
        except (APIError, OSError, ValueError) as exc:
            print(error_message(exc), file=sys.stderr)


def run_light(models: dict, video: Path | None, prompt: str | None) -> int:
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise ValueError("Light mode requires OPENROUTER_API_KEY.")
    for key in ("agent", "video_understanding", "transcription", "speech", "voice"):
        if not isinstance(models.get(key), str) or not models[key].strip():
            raise ValueError(f"Expected a non-empty models.{key} in the workspace config.")
    with OpenAI(api_key=api_key, base_url=BASE_URL, timeout=120, max_retries=0) as client:
        session = LightSession(client, models)
        if prompt is None:
            interact(session, video)
        else:
            try:
                print(session.ask(prompt, video))
            except APIError as exc:
                raise ValueError(error_message(exc)) from None
    return 0
