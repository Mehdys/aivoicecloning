from __future__ import annotations

import json
import logging
from pathlib import Path

from llm.gemini_client import GeminiClient

from core.actions import execute_actions
from core.exceptions import LLMError, STTError, TTSError, VoiceError
from core.paths import new_tts_output_path, voice_id_path
from engines.stt.elevenlabs_stt import ElevenLabsSTT
from engines.tts.elevenlabs_tts import ElevenLabsTTS
from core.speak import _play_audio  # reuse existing playback helper
from utils.audio import AudioError, capture_audio


logger = logging.getLogger(__name__)


def _read_voice_id(voice_name: str) -> str:
    path = voice_id_path(voice_name)
    if not path.exists():
        raise VoiceError(
            f"Missing voice_id file at {path}. Run 'clone' first to register the voice."
        )
    voice_id = path.read_text(encoding="utf-8").strip()
    if not voice_id:
        raise VoiceError(f"voice_id file at {path} is empty.")
    return voice_id


def run_conversation(
    voice_name: str,
    llm_model: str = "gemini-2.5-flash-lite",
    *,
    duration_s: float = 5.0,
    sample_rate: int = 16000,
    prompt_prefix: str = "",
) -> None:
    """Run a speech-to-speech loop using ElevenLabs + Gemini."""

    if duration_s <= 0:
        raise ValueError("duration_s must be positive.")
    if sample_rate <= 0:
        raise ValueError("sample_rate must be positive.")

    voice_id = _read_voice_id(voice_name)

    stt = ElevenLabsSTT()
    tts = ElevenLabsTTS()
    
    # System prompt for a warm, proactive desktop agent that returns JSON plans.
    system_prompt = (
        "You are a warm, friendly AI assistant controlling a macOS desktop for the user. "
        "You must ALWAYS reply with ONLY a single JSON object and nothing else. "
        "JSON schema:\n"
        "{\n"
        '  \"thought\": \"short internal reasoning in user language (optional)\",\n'
        "  \"actions\": [\n"
        "    {\"type\": \"open_app\", \"target\": \"Safari\"},\n"
        "    {\"type\": \"open_url\", \"url\": \"https://www.youtube.com\"},\n"
        "    {\"type\": \"open_folder\", \"path\": \"~/Downloads\"},\n"
        "    {\"type\": \"focus_app\", \"target\": \"Safari\"},\n"
        "    {\"type\": \"close_front_app\"}\n"
        "  ],\n"
        '  \"say\": \"short, warm sentence to speak to the user in their language\"\n'
        "}\n"
        "Only use these action types. actions may be empty if no action is needed. "
        "Keep 'say' very short (1–2 sentences), warm and conversational. "
        "Do NOT explain the JSON, do NOT add extra text or backticks."
    )
    llm = GeminiClient(model=llm_model, system_prompt=system_prompt)

    logger.info(
        "Starting conversation loop: voice=%s, model=%s, duration=%.1fs",
        voice_name,
        llm_model,
        duration_s,
    )

    turn = 1
    while True:
        logger.info("Turn %d: recording...", turn)
        print(f"\n🎤 Recording... ({duration_s:.0f}s)")  # More concise feedback
        try:
            audio_path = capture_audio(duration_s=duration_s, sample_rate=sample_rate)
        except AudioError as exc:
            raise VoiceError(f"Failed to capture microphone audio: {exc}") from exc

        try:
            transcript = stt.transcribe(str(audio_path))
        except STTError as exc:
            raise STTError(f"STT failed on recorded audio: {exc}") from exc

        if not transcript.strip():
            logger.info("Turn %d: empty transcript, skipping LLM/TTS.", turn)
            print("⚠️  No speech detected. Try again.\n")
            turn += 1
            continue

        logger.info("Turn %d transcript: %s", turn, transcript)
        print(f"💬 You: {transcript}")
        
        # Build agent prompt: user utterance only; system prompt already defines schema.
        user_message = transcript.strip()
        if prompt_prefix:
            prompt = f"{prompt_prefix}{user_message}"
        else:
            prompt = user_message

        # Ask LLM for a JSON plan (actions + say).
        try:
            plan_json = llm.generate(prompt)
        except LLMError as exc:
            raise LLMError(f"LLM generation failed: {exc}") from exc

        logger.info("Turn %d raw plan JSON: %s", turn, plan_json)

        # Try to parse raw JSON; if that fails, attempt to extract a JSON object substring.
        try:
            plan = json.loads(plan_json)
        except json.JSONDecodeError as exc:
            logger.warning("Failed to parse LLM JSON plan directly: %s", exc)
            plan = None
            if isinstance(plan_json, str):
                start = plan_json.find("{")
                end = plan_json.rfind("}")
                if start != -1 and end != -1 and end > start:
                    candidate = plan_json[start : end + 1]
                    try:
                        plan = json.loads(candidate)
                        logger.info("Successfully parsed JSON from substring")
                    except json.JSONDecodeError as exc2:
                        logger.warning("Failed to parse JSON substring: %s", exc2)

            if plan is None:
                # Fallback: no actions, generic spoken reply.
                fallback_text = (
                    "Je ne suis pas sûr de ce que tu veux faire, "
                    "mais je peux essayer de t'aider si tu reformules."
                )
                logger.info("Using fallback text because JSON plan parsing failed")
                print(f"🤖 Assistant: {fallback_text}")
                out_path = new_tts_output_path(voice_name)
                tts.synthesize(text=fallback_text, voice_id=voice_id, out_path=str(out_path))
                _play_audio(out_path)
                turn += 1
                continue

        # Execute desktop actions and get a short confirmation string to speak.
        try:
            confirmation_text = execute_actions(plan)
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("Error while executing actions: %s", exc)
            confirmation_text = (
                "J'ai essayé d'exécuter ta demande, mais quelque chose a bloqué."
            )

        logger.info("Turn %d confirmation text: %s", turn, confirmation_text)
        print(f"🤖 Assistant: {confirmation_text}")

        out_path = new_tts_output_path(voice_name)
        try:
            tts.synthesize(text=confirmation_text, voice_id=voice_id, out_path=str(out_path))
        except TTSError as exc:
            raise TTSError(f"TTS failed for reply: {exc}") from exc

        _play_audio(out_path)
        turn += 1


