from __future__ import annotations

from typing import List

import pytest
from typer.testing import CliRunner

from main import app
from core.exceptions import DoctorError, STTError, TTSError, VoiceError


runner = CliRunner()


class DummyCheck:
    def __init__(self, name: str, ok: bool, detail: str = "", fix: str | None = None) -> None:
        self.name = name
        self.ok = ok
        self.detail = detail
        self.fix = fix


class DummyReport:
    def __init__(self, checks: List[DummyCheck], all_ok: bool) -> None:
        self.checks = checks
        self.all_ok = all_ok


def test_doctor_success(monkeypatch):
    import main as main_mod

    def fake_run_doctor() -> DummyReport:
        checks = [DummyCheck("env", True, "ok")]
        return DummyReport(checks=checks, all_ok=True)

    monkeypatch.setattr(main_mod, "run_doctor", fake_run_doctor)

    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 0
    # Basic sanity check on output
    assert "All checks passed" in result.output


def test_doctor_failure(monkeypatch):
    import main as main_mod

    def fail_run_doctor():
        raise DoctorError("missing key")

    monkeypatch.setattr(main_mod, "run_doctor", fail_run_doctor)
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code != 0
    assert "Doctor failed" in result.output


def test_enroll_success(monkeypatch):
    import main as main_mod

    called = {}

    def fake_enroll_voice(**kwargs):
        called.update(kwargs)

    monkeypatch.setattr(main_mod, "enroll_voice", fake_enroll_voice)

    result = runner.invoke(
        app,
        [
            "enroll",
            "--voice",
            "alice",
            "--seconds",
            "10",
            "--sr",
            "8000",
            "--lang",
            "en",
        ],
    )
    assert result.exit_code == 0
    assert called["voice_name"] == "alice"
    assert called["seconds"] == 10.0
    assert called["sample_rate"] == 8000
    assert called["lang"] == "en"


def test_enroll_failure(monkeypatch):
    import main as main_mod

    def fail_enroll_voice(**kwargs):
        raise VoiceError("bad mic")

    monkeypatch.setattr(main_mod, "enroll_voice", fail_enroll_voice)
    result = runner.invoke(app, ["enroll", "--voice", "alice"])
    assert result.exit_code != 0
    assert "Enroll failed" in result.output


def test_clone_success(monkeypatch):
    import main as main_mod

    def fake_clone_voice(voice_name: str) -> str:
        assert voice_name == "alice"
        return "id-123"

    monkeypatch.setattr(main_mod, "clone_voice", fake_clone_voice)
    result = runner.invoke(app, ["clone", "--voice", "alice"])
    assert result.exit_code == 0
    assert "Cloned voice" in result.output


def test_clone_failure(monkeypatch):
    import main as main_mod

    def fail_clone_voice(voice_name: str) -> str:
        raise VoiceError("no source")

    monkeypatch.setattr(main_mod, "clone_voice", fail_clone_voice)
    result = runner.invoke(app, ["clone", "--voice", "alice"])
    assert result.exit_code != 0
    assert "Clone failed" in result.output


def test_speak_success(monkeypatch, tmp_path):
    import main as main_mod

    out_file = tmp_path / "out.wav"

    def fake_speak_text(voice_name: str, text: str, play: bool) -> str:
        out_file.write_bytes(b"wav")
        return str(out_file)

    monkeypatch.setattr(main_mod, "speak_text", fake_speak_text)

    result = runner.invoke(
        app,
        [
            "speak",
            "--voice",
            "alice",
            "--text",
            "hello",
        ],
    )
    assert result.exit_code == 0
    assert "Generated TTS audio" in result.output


def test_speak_failure(monkeypatch):
    import main as main_mod

    def fail_speak_text(*args, **kwargs):
        raise TTSError("tts down")

    monkeypatch.setattr(main_mod, "speak_text", fail_speak_text)
    result = runner.invoke(
        app,
        [
            "speak",
            "--voice",
            "alice",
            "--text",
            "hello",
        ],
    )
    assert result.exit_code != 0
    assert "Speak failed" in result.output


def test_stt_command_success(monkeypatch):
    import main as main_mod

    def fake_transcribe_file(audio_path: str, write_output: bool) -> str:
        assert write_output is True
        return "hi there"

    monkeypatch.setattr(main_mod, "transcribe_file", fake_transcribe_file)

    result = runner.invoke(
        app,
        [
            "stt",
            "--audio",
            "sample.wav",
        ],
    )
    assert result.exit_code == 0
    assert "Transcript:" in result.output
    assert "hi there" in result.output


def test_stt_command_failure(monkeypatch):
    import main as main_mod

    def fail_transcribe_file(*args, **kwargs):
        raise STTError("stt down")

    monkeypatch.setattr(main_mod, "transcribe_file", fail_transcribe_file)

    result = runner.invoke(
        app,
        [
            "stt",
            "--audio",
            "sample.wav",
        ],
    )
    assert result.exit_code != 0
    assert "STT failed" in result.output


