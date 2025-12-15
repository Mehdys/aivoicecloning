from __future__ import annotations

from pathlib import Path

from core.config import voices_root, out_root, sessions_root
from core.paths import (
    VOICE_ID_FILENAME,
    VOICE_META_FILENAME,
    VOICE_SOURCE_FILENAME,
    new_stt_output_path,
    new_tts_output_path,
    session_path,
    voice_dir,
    voice_id_path,
    voice_meta_path,
    voice_source_path,
)


def test_voice_paths_contract(tmp_path, monkeypatch) -> None:
    name = "alice"
    base = voice_dir(name)
    assert base == voices_root() / name

    assert voice_source_path(name) == base / VOICE_SOURCE_FILENAME
    assert voice_id_path(name) == base / VOICE_ID_FILENAME
    assert voice_meta_path(name) == base / VOICE_META_FILENAME


def test_tts_and_stt_outputs_deterministic_suffix(tmp_path, monkeypatch) -> None:
    tts_path = new_tts_output_path("bob")
    assert tts_path.parent == out_root() / "tts"
    assert tts_path.name.endswith("_bob.wav")

    stt_path = new_stt_output_path()
    assert stt_path.parent == out_root() / "stt"
    assert stt_path.suffix == ".txt"


def test_session_path_contract(tmp_path, monkeypatch) -> None:
    p = session_path("session-123")
    assert p == sessions_root() / "session-123.json"


