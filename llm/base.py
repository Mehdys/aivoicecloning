from typing import Protocol


class LLMError(Exception):
    """Raised when LLM generation fails."""


class LLMProvider(Protocol):
    """Protocol for LLM client implementations."""

    def generate(self, prompt: str, *, timeout_s: float = 30.0) -> str:
        """Return generated text for the given prompt."""

