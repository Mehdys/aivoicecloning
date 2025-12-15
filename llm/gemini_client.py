import logging
import os
from typing import Optional

from google import genai

from .base import LLMError, LLMProvider


class GeminiClient(LLMProvider):
    """
    Gemini client implementing the LLMProvider interface using the official
    `google-genai` SDK.

    Auth:
        - Set GEMINI_API_KEY or GOOGLE_API_KEY in your environment (or .env).
    """

    def __init__(
        self,
        model: str = "gemini-2.5-flash-lite",
        *,
        api_key: Optional[str] = None,
        timeout_s: float = 30.0,
        system_prompt: Optional[str] = None,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not key:
            raise LLMError("Missing GEMINI_API_KEY or GOOGLE_API_KEY for Gemini usage.")

        self.model = model
        self.timeout_s = timeout_s
        self.system_prompt = system_prompt
        self.logger = logger or logging.getLogger(__name__)

        # Official Gemini SDK client
        try:
            self.client = genai.Client(api_key=key)
        except Exception as exc:  # pragma: no cover - defensive
            raise LLMError(f"Failed to initialize Gemini client: {exc}") from exc

    def generate(self, prompt: str, *, timeout_s: float | None = None) -> str:
        """Generate a single text response from Gemini for the given prompt."""

        effective_timeout = timeout_s or self.timeout_s

        # Build contents with system prompt if provided
        contents = []
        if self.system_prompt:
            contents.append({"role": "user", "parts": [{"text": self.system_prompt}]})
            contents.append({"role": "model", "parts": [{"text": "Understood. I'll keep responses short and conversational."}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        try:
            # Generate content - system prompt already enforces short responses
            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
            )
        except Exception as exc:
            # The SDK raises its own exceptions; wrap them in LLMError for consistency.
            raise LLMError(f"Gemini request failed: {exc}") from exc

        # The high-level SDK exposes `response.text` for the combined text output.
        text = getattr(response, "text", None)
        if not isinstance(text, str) or not text.strip():
            raise LLMError("Gemini response did not contain usable text")

        self.logger.debug("Gemini generation succeeded")
        return text

