from __future__ import annotations

from typing import Protocol


class TTS(Protocol):
    """Protocol for text-to-speech providers."""

    def synthesize(self, text: str, voice_id: str, out_path: str) -> str:
        """Generate audio for the given text and write it to out_path."""


