from __future__ import annotations

from pathlib import Path
from typing import Final

import requests

from core.config import elevenlabs_api_key, settings
from core.exceptions import STTError

ELEVENLABS_STT_PATH: Final[str] = "/v1/speech-to-text"


class ElevenLabsSTT:
    """ElevenLabs speech-to-text provider."""

    def __init__(self) -> None:
        if not elevenlabs_api_key():
            raise STTError(
                "ELEVENLABS_API_KEY is not set; cannot perform STT."
            )

    def transcribe(self, audio_path: str) -> str:
        """Transcribe the given audio file and return plain text."""

        path = Path(audio_path)
        if not path.exists():
            raise STTError(f"Audio file not found at {audio_path}")

        url = settings.elevenlabs_base_url.rstrip("/") + ELEVENLABS_STT_PATH
        key = elevenlabs_api_key()
        if not key:
            raise STTError("ELEVENLABS_API_KEY is not set; cannot perform STT.")
        headers = {
            "xi-api-key": key,
        }
        data = {
            "model_id": settings.elevenlabs_stt_model,
            # Request plain text transcript so we don't depend on JSON schema details.
            "output_format": "txt",
        }

        try:
            with path.open("rb") as fh:
                files = {
                    "file": (path.name, fh, "audio/wav"),
                }
                response = requests.post(
                    url,
                    headers=headers,
                    files=files,
                    data=data,
                    timeout=settings.http_timeout_seconds,
                )
        except requests.RequestException as exc:  # pragma: no cover - network error
            raise STTError(
                f"Failed to reach ElevenLabs for STT: {exc}"
            ) from exc

        if response.status_code >= 400:
            raise STTError(
                f"ElevenLabs STT failed with status "
                f"{response.status_code}: {response.text}"
            )

        raw = response.text.strip()

        # Try to parse JSON responses and extract human-readable text.
        transcript: str | None
        try:
            payload = response.json()
            transcript = (
                payload.get("text")
                or payload.get("full_text")
                or payload.get("transcript")
            )
            if not isinstance(transcript, str):
                transcript = None
        except ValueError:
            transcript = None

        if not transcript:
            transcript = raw

        transcript = transcript.strip()
        if not transcript:
            raise STTError("ElevenLabs STT returned an empty transcript.")
        return transcript



