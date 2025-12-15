from __future__ import annotations

import os

import pytest

from core.doctor import run_doctor
from core.exceptions import DoctorError


def test_doctor_fails_when_missing_elevenlabs_key(monkeypatch) -> None:
    # Ensure the helper used by doctor reports no key, regardless of env/.env.
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    monkeypatch.setenv("ELEVENLABS_API_KEY", "", prepend=False)

    # Patch elevenlabs_api_key to return None so doctor clearly sees "no key"
    monkeypatch.setattr("core.doctor.elevenlabs_api_key", lambda: None, raising=False)

    with pytest.raises(DoctorError):
        run_doctor()


