from __future__ import annotations

from pathlib import Path

from core.exceptions import STTError
from core.paths import new_stt_output_path
from engines.stt.elevenlabs_stt import ElevenLabsSTT


def transcribe_file(audio_path: str, write_output: bool = True) -> str:
    """Transcribe the given audio file via ElevenLabs STT."""

    path = Path(audio_path)
    if not path.exists():
        raise STTError(f"Audio file not found at {audio_path}")

    stt = ElevenLabsSTT()
    transcript = stt.transcribe(str(path))

    if write_output:
        out_path = new_stt_output_path()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(transcript, encoding="utf-8")

    return transcript


