from __future__ import annotations

from pathlib import Path
from typing import Final

import requests

from core.config import elevenlabs_api_key, settings
from core.exceptions import TTSError

ELEVENLABS_TTS_PATH_TEMPLATE: Final[str] = "/v1/text-to-speech/{voice_id}"


class ElevenLabsTTS:
    """ElevenLabs text-to-speech provider."""

    def __init__(self) -> None:
        if not elevenlabs_api_key():
            raise TTSError(
                "ELEVENLABS_API_KEY is not set; cannot perform TTS."
            )

    def synthesize(self, text: str, voice_id: str, out_path: str) -> str:
        """Generate speech audio into the given output path."""

        if not text.strip():
            raise TTSError("Cannot synthesize empty text.")
        if not voice_id.strip():
            raise TTSError("A non-empty voice_id is required for TTS.")

        key = elevenlabs_api_key()
        if not key:
            raise TTSError("ELEVENLABS_API_KEY is not set; cannot perform TTS.")

        url = settings.elevenlabs_base_url.rstrip("/") + ELEVENLABS_TTS_PATH_TEMPLATE.format(
            voice_id=voice_id
        )
        headers = {
            "xi-api-key": key,
            "Accept": "audio/wav",
        }
        # Use more natural, less robotic voice settings by default.
        # These values can be fine-tuned in the ElevenLabs dashboard if needed.
        json = {
            "text": text,
            "model_id": settings.elevenlabs_tts_model,
            "voice_settings": {
                # Lower stability + higher similarity/style tends to sound more human and expressive
                "stability": 0.35,
                "similarity_boost": 0.85,
                "style": 0.6,
                "use_speaker_boost": True,
            },
        }

        try:
            # Use longer timeout for TTS to handle longer responses
            tts_timeout = max(settings.http_timeout_seconds, 30.0)
            response = requests.post(
                url,
                headers=headers,
                json=json,
                timeout=tts_timeout,
            )
        except requests.RequestException as exc:  # pragma: no cover - network error
            raise TTSError(
                f"Failed to reach ElevenLabs for TTS: {exc}"
            ) from exc

        if response.status_code >= 400:
            raise TTSError(
                f"ElevenLabs TTS failed with status "
                f"{response.status_code}: {response.text}"
            )

        path = Path(out_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(response.content)
        return str(path)


