"""Light Mode runtime, independent of Workflow Mode dependencies."""

import base64
import os
import subprocess
import sys
from collections import deque
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile

from openai import APIConnectionError, APIError, APIStatusError, OpenAI


BASE_URL = "https://openrouter.ai/api/v1"


def endpoint(provider: dict | None = None) -> tuple[str, str]:
    """Return (base_url, api_key) for Light mode.

    Without a ``provider`` mapping this is OpenRouter with OPENROUTER_API_KEY, as before.
    A ``provider`` mapping in config.yml points Light mode at any OpenAI-compatible server
    instead (Ollama, vLLM, LM Studio, a proxy): ``base_url`` plus either a literal
    ``api_key`` (local servers ignore it) or ``api_key_env``, the name of a variable to read.
    """
    if not provider:
        key = os.environ.get("OPENROUTER_API_KEY", "").strip()
        if not key:
            raise ValueError("Light mode requires OPENROUTER_API_KEY.")
        return BASE_URL, key
    if not isinstance(provider, dict):
        raise ValueError("Expected a provider mapping in the workspace config.")
    base = provider.get("base_url")
    if not isinstance(base, str) or not base.startswith(("http://", "https://")):
        raise ValueError("Expected provider.base_url to be an http(s) URL.")
    name = provider.get("api_key_env")
    if name:
        key = os.environ.get(str(name), "").strip()
        if not key:
            raise ValueError(f"Light mode requires {name} for provider.base_url.")
    else:
        key = str(provider.get("api_key") or "local")
    return base.rstrip("/"), key


def local_transcription(model: str) -> str | None:
    """``local:<size>`` selects faster-whisper in-process (e.g. local:large-v3); else None."""
    return model[len("local:"):] or "large-v3" if isinstance(model, str) and model.startswith("local:") else None


@lru_cache(maxsize=1)
def _whisper(size):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise ValueError("models.transcription local:* needs 'pip install faster-whisper'.") from None
    try:
        return WhisperModel(size, device="auto", compute_type="default")
    except Exception:  # no usable GPU runtime: fall back instead of failing the tool
        return WhisperModel(size, device="cpu", compute_type="int8")


def local_segments(path: Path, size: str):
    model = _whisper(size)
    # Decode with FFmpeg (already required) instead of faster-whisper's PyAV path, which breaks
    # whenever PyAV changes its open() keywords (e.g. av>=16 dropped metadata_errors).
    import numpy
    pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1",
                          "-ar", "16000", "pipe:1"], capture_output=True, check=True, timeout=600).stdout
    audio = numpy.frombuffer(pcm, numpy.int16).astype(numpy.float32) / 32768.0
    segments, _info = model.transcribe(audio, vad_filter=True)
    return segments


def transcribe_locally(path: Path, size: str) -> str:
    text = " ".join(segment.text.strip() for segment in local_segments(path, size)).strip()
    if not text:
        raise ValueError("No speech found in this excerpt.")
    return text
VIDEO_TYPES = {".mp4": "video/mp4", ".webm": "video/webm"}
MAX_MEDIA_BYTES = 16 * 1024 * 1024
SYSTEM = (
    "You are VideoAgent in Light mode. Help with video analysis and editing plans. "
    "Respond in the user's language. Ground claims about footage in the attached video "
    "or prior discussion. Do not claim to have edited or exported files. "
    "If a follow-up needs new visual evidence, ask the user to attach the video again."
)
HELP = (
    "Light mode | Chat\n"
    "/video PATH       Attach an MP4 or WebM to the next question only\n"
    "/transcribe PATH  Send a WAV, MP3 or M4A for transcription\n"
    "/speak TEXT       Save narration as a new WAV file\n"
    "/clear            Clear chat history and any pending video\n"
    "/help             Show commands\n"
    "/exit             End the session"
)


def validate_media(path: Path, extensions) -> None:
    if path.suffix.lower() not in extensions:
        raise ValueError(f"Expected one of: {', '.join(extensions)}.")
    if not path.is_file():
        raise ValueError(f"Not a regular file: {path}")
    if not 0 < path.stat().st_size <= MAX_MEDIA_BYTES:
        raise ValueError("Light mode requires a non-empty clip of at most 16 MiB. Trim the file first.")


def read_media(path: Path, extensions) -> bytes:
    validate_media(path, extensions)
    with path.open("rb") as stream:
        data = stream.read(MAX_MEDIA_BYTES + 1)
    if not data or len(data) > MAX_MEDIA_BYTES:
        raise ValueError("Light mode requires a non-empty clip of at most 16 MiB. Trim the file first.")
    return data


class LightSession:
    def __init__(self, client: OpenAI, models: dict, *, use_frames: bool = False):
        self.client = client
        self.models = models
        self.use_frames = use_frames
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
            if self.use_frames:
                from videoagent_pi.vision import clip_frame_content

                validate_media(video, VIDEO_TYPES)
                content = clip_frame_content(video, prompt)
            else:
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

    def transcribe_segments(self, path: Path):
        """Keep timing for indexing without adding audio chunks to chat history."""
        model = self.models["transcription"]
        size = local_transcription(model)
        if size:
            return local_segments(path, size)
        response = self.client.audio.transcriptions.create(
            model=model, file=("audio.wav", read_media(path, (".wav",))),
            response_format="verbose_json",
        )
        segments = getattr(response, "segments", None)
        if segments is None or (not segments and (getattr(response, "text", "") or "").strip()):
            raise ValueError("Indexing needs segment timestamps. Use a verbose_json transcription model or local:small.")
        return segments

    def transcribe(self, path: Path) -> str:
        size = local_transcription(self.models["transcription"])
        if size:
            text = transcribe_locally(path, size)
            self.remember("Transcribe the attached audio.", text)
            return text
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
        if self.models.get("speech", "").strip().lower() == "none":
            raise ValueError("Speech generation is disabled in this workspace (models.speech: none).")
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


def run_light(models: dict, video: Path | None, prompt: str | None, provider: dict | None = None) -> int:
    base_url, api_key = endpoint(provider)
    for key in ("agent", "video_understanding", "transcription", "speech", "voice"):
        if not isinstance(models.get(key), str) or not models[key].strip():
            raise ValueError(f"Expected a non-empty models.{key} in the workspace config.")
    with OpenAI(api_key=api_key, base_url=base_url, timeout=120, max_retries=0) as client:
        session = LightSession(client, models, use_frames=(provider or {}).get("video_input") == "frames")
        if prompt is None:
            interact(session, video)
        else:
            try:
                print(session.ask(prompt, video))
            except APIError as exc:
                raise ValueError(error_message(exc)) from None
    return 0
