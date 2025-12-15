from __future__ import annotations

import platform
import subprocess
from pathlib import Path

from core.exceptions import TTSError, VoiceError
from core.paths import new_tts_output_path, voice_id_path
from engines.tts.elevenlabs_tts import ElevenLabsTTS


def _read_voice_id(voice_name: str) -> str:
    path = voice_id_path(voice_name)
    if not path.exists():
        raise VoiceError(
            f"Missing voice_id file at {path}. Run 'clone' first to register the voice."
        )
    voice_id = path.read_text(encoding="utf-8").strip()
    if not voice_id:
        raise VoiceError(f"voice_id file at {path} is empty.")
    return voice_id


def _play_audio(path: Path) -> None:
    system = platform.system().lower()
    try:
        if system == "darwin":
            subprocess.run(["afplay", str(path)], check=False)
        elif system == "linux":
            subprocess.run(["aplay", str(path)], check=False)
        else:  # pragma: no cover - platform dependent
            raise TTSError(
                f"Automatic playback is not supported on this platform ({system})."
            )
    except FileNotFoundError as exc:  # pragma: no cover - missing tools
        raise TTSError(
            "Playback tool not found. Install 'afplay' (macOS) or 'aplay' (Linux), "
            "or open the WAV file manually."
        ) from exc


def speak_text(voice_name: str, text: str, play: bool) -> Path:
    """Generate speech for the given text and (optionally) play it."""

    voice_id = _read_voice_id(voice_name)
    tts = ElevenLabsTTS()
    out_path = new_tts_output_path(voice_name)
    tts.synthesize(text=text, voice_id=voice_id, out_path=str(out_path))

    if play:
        _play_audio(out_path)

    return out_path


