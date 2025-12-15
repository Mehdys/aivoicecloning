from __future__ import annotations

from core.exceptions import VoiceError
from core.paths import voice_id_path, voice_source_path
from engines.voice.elevenlabs_voice import ElevenLabsVoiceRegistry


def clone_voice(voice_name: str) -> str:
    """Create a cloned voice on ElevenLabs from a previously enrolled sample."""

    source = voice_source_path(voice_name)
    if not source.exists():
        raise VoiceError(
            f"Missing source sample at {source}. Run 'enroll' first."
        )

    registry = ElevenLabsVoiceRegistry()
    voice_id = registry.create_voice(name=voice_name, sample_path=str(source))

    target = voice_id_path(voice_name)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(voice_id, encoding="utf-8")

    return voice_id


