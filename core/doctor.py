from __future__ import annotations

from dataclasses import dataclass
from typing import List

import requests
import sounddevice as sd

from core.config import elevenlabs_api_key, settings
from core.exceptions import DoctorError


@dataclass
class DoctorCheck:
    name: str
    ok: bool
    detail: str
    fix: str


@dataclass
class DoctorReport:
    checks: List[DoctorCheck]

    @property
    def all_ok(self) -> bool:
        return all(c.ok for c in self.checks)


def run_doctor() -> DoctorReport:
    """Run readiness checks for microphone, ElevenLabs API, and optional Ollama."""

    checks: list[DoctorCheck] = []

    # Microphone devices
    try:
        devices = sd.query_devices()
        ok = len(devices) > 0
        checks.append(
            DoctorCheck(
                name="Microphone devices",
                ok=ok,
                detail=f"{len(devices)} device(s) detected" if ok else "No devices found",
                fix="Ensure your microphone is connected and accessible to the OS.",
            )
        )
    except Exception as exc:  # pragma: no cover - system dependent
        checks.append(
            DoctorCheck(
                name="Microphone devices",
                ok=False,
                detail=f"Failed to query devices: {exc}",
                fix="Verify sounddevice installation and OS audio permissions.",
            )
        )

    # ElevenLabs API key
    key = elevenlabs_api_key()
    if key:
        checks.append(
            DoctorCheck(
                name="ELEVENLABS_API_KEY",
                ok=True,
                detail="API key is set in environment.",
                fix="",
            )
        )
    else:
        checks.append(
            DoctorCheck(
                name="ELEVENLABS_API_KEY",
                ok=False,
                detail="Missing ELEVENLABS_API_KEY environment variable.",
                fix="Export ELEVENLABS_API_KEY or add it to your .env file.",
            )
        )

    # ElevenLabs reachability (only if key present)
    if key:
        try:
            resp = requests.get(
                settings.elevenlabs_base_url.rstrip("/") + "/v1/voices",
                headers={"xi-api-key": key},
                timeout=settings.http_timeout_seconds,
            )
            ok = resp.status_code == 200
            checks.append(
                DoctorCheck(
                    name="ElevenLabs API",
                    ok=ok,
                    detail=f"HTTP {resp.status_code}",
                    fix="Check your network connection and API key validity in the ElevenLabs dashboard."
                    if not ok
                    else "",
                )
            )
        except requests.RequestException as exc:  # pragma: no cover - network error
            checks.append(
                DoctorCheck(
                    name="ElevenLabs API",
                    ok=False,
                    detail=f"Request failed: {exc}",
                    fix="Check your internet connection and firewall/proxy settings.",
                )
            )
    else:
        checks.append(
            DoctorCheck(
                name="ElevenLabs API",
                ok=False,
                detail="Skipped because ELEVENLABS_API_KEY is missing.",
                fix="Set ELEVENLABS_API_KEY to test ElevenLabs connectivity.",
            )
        )

    # Optional Ollama reachability
    try:
        resp = requests.get(
            settings.ollama_base_url.rstrip("/") + "/api/tags",
            timeout=settings.http_timeout_seconds,
        )
        ok = resp.status_code == 200
        checks.append(
            DoctorCheck(
                name="Ollama (optional)",
                ok=ok,
                detail=f"HTTP {resp.status_code}",
                fix="Ensure `ollama serve` is running and reachable at the configured URL."
                if not ok
                else "",
            )
        )
    except requests.RequestException as exc:  # pragma: no cover - network error
        checks.append(
            DoctorCheck(
                name="Ollama (optional)",
                ok=False,
                detail=f"Request failed: {exc}",
                fix="Start Ollama (`ollama serve`) or adjust the configured ollama_base_url.",
            )
        )

    report = DoctorReport(checks=checks)

    if not key:
        # Explicit failure condition for tests and clear behavior.
        raise DoctorError("ELEVENLABS_API_KEY is missing; see doctor checks for details.")

    return report


