import logging
import tempfile
from pathlib import Path

import numpy as np
import sounddevice as sd
from scipy.io import wavfile

logger = logging.getLogger(__name__)


class AudioError(Exception):
    """Raised when audio capture or writing fails."""


def capture_audio(duration_s: float = 5.0, sample_rate: int = 16000) -> Path:
    """Record audio from the default microphone and write to a temporary WAV file."""
    if duration_s <= 0:
        raise AudioError("Duration must be positive.")

    frames = int(duration_s * sample_rate)
    logger.info("Recording audio: %.1fs at %d Hz", duration_s, sample_rate)
    try:
        recording = sd.rec(frames, samplerate=sample_rate, channels=1, dtype="float32")
        sd.wait()
        int_samples = _to_int16(recording)
        path = write_wav(int_samples, sample_rate)
        logger.info("Captured audio to %s", path)
        return path
    except Exception as exc:  # pragma: no cover - wrapped for clarity
        raise AudioError("Failed to capture audio") from exc


def write_wav(samples: np.ndarray, sample_rate: int, suffix: str = ".wav") -> Path:
    """Write int16 mono samples to a temporary WAV file."""
    try:
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        path = Path(temp_file.name)
        wavfile.write(path, sample_rate, samples)
        return path
    except Exception as exc:  # pragma: no cover - wrapped for clarity
        raise AudioError("Failed to write WAV file") from exc


def _to_int16(samples: np.ndarray) -> np.ndarray:
    """Convert float32 samples in [-1,1] to int16 mono."""
    if samples.ndim > 1 and samples.shape[1] > 1:
        samples = samples[:, 0:1]

    clipped = np.clip(samples, -1.0, 1.0)
    return (clipped * 32767).astype(np.int16)

