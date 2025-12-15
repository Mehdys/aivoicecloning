from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .config import out_root, sessions_root, voices_root


VOICE_SOURCE_FILENAME = "source.wav"
VOICE_ID_FILENAME = "voice_id.txt"
VOICE_META_FILENAME = "voice.json"


def voice_dir(voice_name: str) -> Path:
    """Directory containing all artifacts for a given enrolled voice."""

    return voices_root() / voice_name


def voice_source_path(voice_name: str) -> Path:
    """Path to the enrolled source WAV for the given voice."""

    return voice_dir(voice_name) / VOICE_SOURCE_FILENAME


def voice_id_path(voice_name: str) -> Path:
    """Path to the stored ElevenLabs voice_id for the given voice."""

    return voice_dir(voice_name) / VOICE_ID_FILENAME


def voice_meta_path(voice_name: str) -> Path:
    """Path to the metadata JSON for the given voice."""

    return voice_dir(voice_name) / VOICE_META_FILENAME


def tts_out_dir() -> Path:
    """Directory where generated TTS audio is stored."""

    return out_root() / "tts"


def stt_out_dir() -> Path:
    """Directory where STT transcripts are stored."""

    return out_root() / "stt"


def sessions_dir() -> Path:
    """Directory where session metadata files are stored."""

    return sessions_root()


def _timestamp() -> str:
    """Return an ISO-like UTC timestamp safe for filenames."""

    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def new_tts_output_path(voice_name: str) -> Path:
    """Return a deterministic path for a new TTS output WAV."""

    return tts_out_dir() / f"{_timestamp()}_{voice_name}.wav"


def new_stt_output_path() -> Path:
    """Return a deterministic path for a new STT transcript."""

    return stt_out_dir() / f"{_timestamp()}.txt"


def session_path(session_id: str) -> Path:
    """Path for a (future) chat session JSON file."""

    return sessions_dir() / f"{session_id}.json"


@dataclass(frozen=True)
class VoiceMetadata:
    """Minimal metadata stored for an enrolled voice."""

    created_at: str
    lang: str
    seconds: float
    sample_rate: int


