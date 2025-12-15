from __future__ import annotations

from typing import Protocol


class STT(Protocol):
    """Protocol for speech-to-text providers."""

    def transcribe(self, audio_path: str) -> str:
        """Return transcript for the given audio file."""


