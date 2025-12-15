from __future__ import annotations

from pathlib import Path

import pytest

from engines.tts.elevenlabs_tts import ElevenLabsTTS
from engines.voice.elevenlabs_voice import ElevenLabsVoiceRegistry
from core.exceptions import TTSError, VoiceError


class DummyResponse:
    def __init__(self, status_code=200, content=b"", json_data=None, text=""):
        self.status_code = status_code
        self.content = content
        self._json = json_data or {}
        self.text = text

    def json(self):
        return self._json


def test_tts_synthesize_happy_path(tmp_path, monkeypatch):
    # Ensure API key is "present"
    monkeypatch.setenv("ELEVENLABS_API_KEY", "test-key")

    def fake_api_key():
        return "test-key"

    monkeypatch.setattr("engines.tts.elevenlabs_tts.elevenlabs_api_key", fake_api_key)
    monkeypatch.setattr(
        "engines.tts.elevenlabs_tts.requests.post",
        lambda *args, **kwargs: DummyResponse(200, content=b"wav-bytes"),
    )

    out_path = tmp_path / "out.wav"
    tts = ElevenLabsTTS()
    result = tts.synthesize("hello", voice_id="voice-1", out_path=str(out_path))

    assert Path(result).exists()
    assert Path(result).read_bytes() == b"wav-bytes"


def test_tts_rejects_empty_text(monkeypatch, tmp_path):
    monkeypatch.setenv("ELEVENLABS_API_KEY", "test-key")
    monkeypatch.setattr(
        "engines.tts.elevenlabs_tts.elevenlabs_api_key", lambda: "test-key"
    )
    tts = ElevenLabsTTS()
    with pytest.raises(TTSError):
        tts.synthesize("   ", voice_id="voice-1", out_path=str(tmp_path / "x.wav"))


def test_voice_registry_create_voice_happy_path(tmp_path, monkeypatch):
    sample = tmp_path / "sample.wav"
    sample.write_bytes(b"fake-audio")

    monkeypatch.setenv("ELEVENLABS_API_KEY", "test-key")
    monkeypatch.setattr(
        "engines.voice.elevenlabs_voice.elevenlabs_api_key", lambda: "test-key"
    )

    def fake_post(url, headers, files, data, timeout):
        # Basic sanity checks on payload
        assert "name" in data
        assert "files" in files
        return DummyResponse(200, json_data={"voice_id": "id-123"})

    monkeypatch.setattr("engines.voice.elevenlabs_voice.requests.post", fake_post)

    registry = ElevenLabsVoiceRegistry()
    voice_id = registry.create_voice("alice", str(sample))
    assert voice_id == "id-123"


def test_voice_registry_missing_sample_raises(monkeypatch):
    monkeypatch.setenv("ELEVENLABS_API_KEY", "test-key")
    monkeypatch.setattr(
        "engines.voice.elevenlabs_voice.elevenlabs_api_key", lambda: "test-key"
    )

    registry = ElevenLabsVoiceRegistry()
    with pytest.raises(VoiceError):
        registry.create_voice("alice", "missing.wav")


