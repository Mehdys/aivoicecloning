from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sounddevice as sd
import soundfile as sf

from core.exceptions import VoiceError
from core.paths import VoiceMetadata, voice_dir, voice_meta_path, voice_source_path


def enroll_voice(
    voice_name: str,
    seconds: float,
    sample_rate: int,
    device: int | None,
    lang: str,
) -> None:
    """Record audio from the microphone and store it as a voice sample."""

    if seconds <= 0:
        raise VoiceError("Recording duration must be positive.")
    if sample_rate <= 0:
        raise VoiceError("Sample rate must be positive.")

    directory = voice_dir(voice_name)
    directory.mkdir(parents=True, exist_ok=True)

    source = voice_source_path(voice_name)
    meta_path = voice_meta_path(voice_name)

    frames = int(seconds * sample_rate)

    try:
        recording = sd.rec(
            frames,
            samplerate=sample_rate,
            channels=1,
            dtype="float32",
            device=device,
        )
        sd.wait()
    except Exception as exc:  # pragma: no cover - hardware dependent
        raise VoiceError(f"Failed to record from microphone: {exc}") from exc

    if recording is None or recording.size == 0:
        raise VoiceError("Recorded audio is empty; please try again.")

    duration_actual = recording.shape[0] / float(sample_rate)

    # Check that we actually captured a signal and not pure silence / noise floor.
    audio_float = np.asarray(recording, dtype="float32")
    peak_level = float(np.max(np.abs(audio_float)))
    if peak_level < 0.01:
        raise VoiceError(
            "Recorded signal level is extremely low; your microphone may not be "
            "capturing audio. Check input device and input gain, then try again."
        )

    # Basic validation: require at least 80% of requested duration.
    if duration_actual < 0.8 * seconds:
        raise VoiceError(
            f"Recording too short ({duration_actual:.1f}s); expected about {seconds:.1f}s."
        )

    # Normalize to int16 for WAV writing.
    audio_int16 = np.int16(np.clip(audio_float, -1.0, 1.0) * 32767)

    sf.write(str(source), audio_int16, sample_rate, subtype="PCM_16")

    metadata = VoiceMetadata(
        created_at=datetime.now(timezone.utc).isoformat(),
        lang=lang,
        seconds=float(seconds),
        sample_rate=sample_rate,
    )
    meta_path.write_text(
        "{"
        f"\"created_at\": \"{metadata.created_at}\", "
        f"\"lang\": \"{metadata.lang}\", "
        f"\"seconds\": {metadata.seconds}, "
        f"\"sample_rate\": {metadata.sample_rate}"
        "}\n",
        encoding="utf-8",
    )


