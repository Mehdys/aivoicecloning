from __future__ import annotations

from pathlib import Path

import pytest

from core.clone_voice import clone_voice
from core.exceptions import VoiceError


def test_clone_voice_missing_source(tmp_path, monkeypatch):
    # Run with cwd under tmp_path so voices_root points there
    monkeypatch.chdir(tmp_path)

    with pytest.raises(VoiceError):
        clone_voice("alice")


def test_clone_voice_writes_voice_id(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    from core.paths import voice_source_path, voice_id_path

    src = voice_source_path("alice")
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_bytes(b"fake-audio")

    def fake_create_voice(self, name: str, sample_path: str) -> str:
        assert name == "alice"
        assert Path(sample_path).exists()
        return "id-123"

    monkeypatch.setattr(
        "core.clone_voice.ElevenLabsVoiceRegistry.create_voice", fake_create_voice, raising=False
    )

    voice_id = clone_voice("alice")
    assert voice_id == "id-123"

    vid_path = voice_id_path("alice")
    assert vid_path.exists()
    assert vid_path.read_text(encoding="utf-8") == "id-123"



