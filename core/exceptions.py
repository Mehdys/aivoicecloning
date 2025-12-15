from __future__ import annotations


class DoctorError(RuntimeError):
    """Raised when doctor checks fail in a non-recoverable way."""


class VoiceError(RuntimeError):
    """Raised for voice enrollment or cloning failures."""


class TTSError(RuntimeError):
    """Raised for text-to-speech failures."""


class STTError(RuntimeError):
    """Raised for speech-to-text failures."""


class LLMError(RuntimeError):
    """Reserved for future LLM-related failures."""


