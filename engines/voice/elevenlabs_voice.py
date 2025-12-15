from __future__ import annotations

from pathlib import Path
from typing import Final

import requests

from core.config import elevenlabs_api_key, settings
from core.exceptions import VoiceError

ELEVENLABS_ADD_VOICE_PATH: Final[str] = "/v1/voices/add"


class ElevenLabsVoiceRegistry:
    """ElevenLabs implementation of voice cloning / registry."""

    def __init__(self) -> None:
        if not elevenlabs_api_key():
            raise VoiceError(
                "ELEVENLABS_API_KEY is not set; cannot create voices."
            )

    def create_voice(self, name: str, sample_path: str) -> str:
        """Create a new ElevenLabs voice from the given WAV sample."""

        url = settings.elevenlabs_base_url.rstrip("/") + ELEVENLABS_ADD_VOICE_PATH
        path = Path(sample_path)
        if not path.exists():
            raise VoiceError(f"Sample audio not found at {sample_path}")

        key = elevenlabs_api_key()
        if not key:
            raise VoiceError("ELEVENLABS_API_KEY is not set; cannot create voices.")

        headers = {
            "xi-api-key": key,
        }

        # ElevenLabs expects audio samples under the "files" field.
        data = {
            "name": name,
        }

        try:
            with path.open("rb") as fh:
                files = {
                    "files": (path.name, fh, "audio/wav"),
                }
                response = requests.post(
                    url,
                    headers=headers,
                    files=files,
                    data=data,
                    timeout=settings.http_timeout_seconds,
                )
        except requests.RequestException as exc:  # pragma: no cover - network error
            raise VoiceError(f"Failed to reach ElevenLabs for voice cloning: {exc}") from exc

        if response.status_code >= 400:
            raise VoiceError(
                f"ElevenLabs voice cloning failed with status "
                f"{response.status_code}: {response.text}"
            )

        try:
            payload = response.json()
        except ValueError as exc:
            raise VoiceError(
                "ElevenLabs voice cloning returned invalid JSON."
            ) from exc

        voice_id = payload.get("voice_id")
        if not isinstance(voice_id, str) or not voice_id:
            raise VoiceError(
                "ElevenLabs voice cloning response did not contain a valid 'voice_id'."
            )
        return voice_id


