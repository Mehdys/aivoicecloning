from __future__ import annotations

from typing import Protocol


class VoiceRegistry(Protocol):
    """Protocol for voice registry / cloning providers."""

    def create_voice(self, name: str, sample_path: str) -> str:
        """Create a new voice and return its provider-specific ID."""


