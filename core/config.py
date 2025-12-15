from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central application settings loaded from environment variables."""

    elevenlabs_api_key: str | None = Field(
        default=None, env="ELEVENLABS_API_KEY"
    )
    elevenlabs_base_url: str = Field(
        default="https://api.elevenlabs.io"
    )

    elevenlabs_tts_model: str = Field(
        default="eleven_multilingual_v2"
    )
    elevenlabs_stt_model: str = Field(
        default="scribe_v1"
    )

    http_timeout_seconds: float = Field(default=15.0)

    ollama_base_url: str = Field(
        default="http://localhost:11434"
    )

    # Optional default ElevenLabs voice used for initial greeting TTS
    elevenlabs_default_voice_id: str | None = Field(
        default=None, env="ELEVENLABS_DEFAULT_VOICE_ID"
    )

    environment: Literal["dev", "prod", "test"] = Field(
        default="dev"
    )

    class Config:
        # We no longer let pydantic read .env directly; a custom helper does that.
        env_file = None
        case_sensitive = False

    @validator("http_timeout_seconds")
    def _validate_timeout(cls, v: float) -> float:  # noqa: D401
        """Ensure timeout is positive."""
        if v <= 0:
            raise ValueError("http_timeout_seconds must be > 0")
        return v


settings = Settings()


def elevenlabs_api_key() -> str | None:
    """Return ELEVENLABS_API_KEY from env or .env file (without requiring pydantic)."""

    key = os.getenv("ELEVENLABS_API_KEY")
    if key:
        return key

    env_path = project_root() / ".env"
    if env_path.exists():
        try:
            for line in env_path.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                if "=" not in stripped:
                    continue
                name, value = stripped.split("=", 1)
                if name.strip() == "ELEVENLABS_API_KEY":
                    # Strip surrounding quotes if present
                    val = value.strip().strip('"').strip("'")
                    if val:
                        return val
        except OSError:
            # Best-effort; fall through to None
            pass
    return None


def project_root() -> Path:
    """Return the project root directory."""

    # This file lives in core/config.py → root is two levels up.
    return Path(__file__).resolve().parents[1]


def voices_root() -> Path:
    """Root directory for enrolled voices."""

    return project_root() / "voices"


def out_root() -> Path:
    """Root directory for all output artifacts."""

    return project_root() / "out"


def sessions_root() -> Path:
    """Root directory for session metadata files."""

    return project_root() / "sessions"


