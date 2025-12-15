import numpy as np
from scipy.io import wavfile

from utils import audio


def test_capture_audio_writes_wav(monkeypatch, tmp_path):
    def fake_rec(frames, samplerate, channels, dtype):
        return np.zeros((frames, channels), dtype=np.float32)

    def fake_named_tempfile(delete=False, suffix=".wav"):
        class _Tmp:
            name = str(tmp_path / "captured.wav")

        return _Tmp()

    monkeypatch.setattr(audio.sd, "rec", fake_rec)
    monkeypatch.setattr(audio.sd, "wait", lambda: None)
    monkeypatch.setattr(audio.tempfile, "NamedTemporaryFile", fake_named_tempfile)

    path = audio.capture_audio(duration_s=0.01, sample_rate=16000)
    assert path.exists()

    sample_rate, data = wavfile.read(path)
    assert sample_rate == 16000
    assert data.dtype == np.int16
    if data.ndim == 1:
        assert data.size > 0
    else:
        assert data.shape[1] == 1


def test_capture_audio_invalid_duration():
    try:
        audio.capture_audio(duration_s=0)
    except audio.AudioError as exc:
        assert "Duration must be positive" in str(exc)
    else:  # pragma: no cover
        assert False, "Expected AudioError"

