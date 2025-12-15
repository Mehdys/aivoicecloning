# voice-ai-core — Architecture & Implementation Plan

## 1) Executive summary
- Build: Local-first CLI; mic → local Whisper STT → local Ollama (Llama 3) → print reply.
- Postpone: TTS, voice cloning, UI/streaming, cloud/RAG, persistence, convo memory.
- Done means: single `voice-ai-core` CLI command captures ~5s speech, transcribes, sends to LLM, prints response with logs and basic error handling + tests (unit adapters + smoke pipeline).

## 2) Tech choices + rationale
- Language: Python 3.10+ (typing, dataclasses, std logging).
- STT: `faster-whisper` (CUDA/Metal support, faster, deterministic). Model default: `medium.en`; allow override via env/CLI.
- Mic capture: `sounddevice` + `numpy`; writes temp WAV (16kHz mono, 16-bit PCM) via `scipy.io.wavfile`.
- LLM: Ollama local server; model `llama3` (or `llama3:instruct` if installed). Command to ensure: `ollama pull llama3`; health check via HTTP 11434 `/api/tags`.
- Logging: Python `logging` with module-level logger; uniform format `%(asctime)s %(levelname)s %(name)s - %(message)s`; console handler only for now; DEBUG optional via env flag.

## 3) Architecture overview
ASCII pipeline:
```
[Mic] --> [Audio Capture -> temp wav] --> [STTProvider (Whisper)] --> transcript
                                                 |
                             [LLMProvider (Ollama client)] <-- prompt build
                                                 |
                                          terminal output
```
- Modules: `utils` (audio, logging), `stt` (adapters), `llm` (adapters), `core/pipeline.py` orchestrates, `main.py` CLI.
- Interfaces live in `stt/base.py` and `llm/base.py`; pipeline depends only on bases.
- Swapping providers: implement new adapter inheriting base interface and register via factory/constructor injection in `pipeline`.

## 4) Folder structure (final)
- `main.py` — CLI entrypoint; parse args/env; call pipeline; format output.
- `core/pipeline.py` — Orchestrates capture→STT→LLM; timings, error flow.
- `stt/base.py` — `STTProvider` protocol/ABC; exceptions.
- `stt/whisper_stt.py` — Faster-Whisper adapter; model load/cache; transcribe file.
- `llm/base.py` — `LLMProvider` protocol/ABC; exceptions.
- `llm/ollama_client.py` — Ollama HTTP client; prompt builder; timeout handling.
- `utils/audio.py` — Mic capture to WAV; validation; temp file helper.
- `utils/logging.py` — Configure standard logger/format.
- `tests/test_pipeline_smoke.py` — End-to-end smoke with small audio fixture/mocks.
- `tests/test_stt_unit.py` — Unit tests for STT adapter (mock model).
- `tests/test_llm_unit.py` — Unit tests for LLM client (mock HTTP).
- `tests/test_audio_unit.py` — Unit tests for audio capture/formatting (mock sounddevice).
- `docs/ARCHITECTURE_AND_STEPS.md` — This plan.

## 5) Interfaces (explicit)
- STT:
```python
class STTProvider(Protocol):
    def transcribe(self, audio_path: str, *, timeout_s: float = 30.0) -> str:
        """Returns transcript; raises STTError on failure/timeout."""
```
- LLM:
```python
class LLMProvider(Protocol):
    def generate(self, prompt: str, *, timeout_s: float = 30.0) -> str:
        """Returns model text; raises LLMError on failure/timeout."""
```
- Pipeline:
```python
class Pipeline:
    def run_once(self) -> dict:
        """
        Returns {"transcript": str, "response": str, "timings": Dict[str, float]}.
        Raises PipelineError with cause; logs at each stage.
        """
```
- Notes: Use typed exceptions (`STTError`, `LLMError`, `AudioError`, `PipelineError`). Timeouts enforced per call. Return strings are plain UTF-8 text; caller prints. Timings in seconds (float).

## 6) Step-by-step implementation plan
**Step 0: env + deps + model**
- [ ] Create venv: `python3 -m venv .venv && source .venv/bin/activate`
- [ ] Install deps: `pip install sounddevice numpy scipy faster-whisper requests typing-extensions`
- [ ] Install dev deps: `pip install pytest`
- [ ] Ensure Ollama running: `ollama serve` (or background service)
- [ ] Pull model: `ollama pull llama3`
- Victory: `ollama list` shows `llama3`; `python -c "import sounddevice"` succeeds.

**Step 1: audio capture → wav**
- Files: `utils/audio.py`, add `capture_audio(duration_s=5, sample_rate=16000) -> Path`; `write_wav(samples, sample_rate) -> Path`.
- Use `sounddevice.rec`, `sd.wait`; convert float32 to int16; write via `scipy.io.wavfile.write` to temp file.
- Tests: `tests/test_audio_unit.py` mocking `sounddevice` to ensure shape + file written.
- Victory: Running a short snippet records and saves a WAV.

**Step 2: STT module (Whisper)**
- Files: `stt/base.py` (protocol + `STTError`), `stt/whisper_stt.py`.
- Implement lazy model load (`WhisperSTT(model_name="medium.en", device="cpu", compute_type="int8")`), `transcribe(audio_path)` returning text.
- Handle missing file, model download failures, timeout via thread or signal (best-effort with `concurrent.futures` timeout).
- Tests: `tests/test_stt_unit.py` mock model `.transcribe` to return known text; assert errors propagate.
- Victory: `WhisperSTT().transcribe("fixtures/hello.wav")` returns string.

**Step 3: LLM module (Ollama client)**
- Files: `llm/base.py` (protocol + `LLMError`), `llm/ollama_client.py`.
- Implement `OllamaClient(model="llama3", host="http://localhost:11434")`; `generate(prompt)` via `requests.post /api/generate` with timeout; handle non-200, JSON errors.
- Add health check helper `ensure_model_available()`.
- Tests: `tests/test_llm_unit.py` mock `requests.post` for success/error/timeout.
- Victory: `OllamaClient().generate("Say hi")` returns string when server up.

**Step 4: pipeline orchestration**
- File: `core/pipeline.py`.
- `Pipeline(audio_capture_fn, stt: STTProvider, llm: LLMProvider, logger)`; `run_once()` captures audio -> wav -> stt -> llm; collects timings; cleans temp file; errors wrapped in `PipelineError`.
- Tests: extend smoke test with fakes for STT/LLM to assert call order and timings.
- Victory: calling `Pipeline(...).run_once()` with fakes returns dict.

**Step 5: CLI entrypoint**
- File: `main.py`.
- Argparse: duration, model names, log level; optional prompt prefix; maybe `--device`.
- Compose logger, audio capture, adapters; call `run_once`; print transcript and response.
- Handle top-level exceptions, exit codes.
- Victory: `python main.py --duration 4` prints transcript+response without crash.

**Step 6: tests (unit + smoke)**
- Write unit tests for audio, stt, llm with mocks.
- Smoke test `tests/test_pipeline_smoke.py` using tiny canned WAV and stub STT/LLM to avoid heavy deps in CI.
- Victory: `pytest` passes locally.

**Step 7: README outline**
- Add sections: Overview, Requirements, Install, Running, Configuration, Troubleshooting, Tests, Future work.
- Victory: Placeholder README with headings only.

**Step 8: git commits suggestions**
- `chore: bootstrap project structure`
- `feat: add audio capture utils`
- `feat: implement whisper stt adapter`
- `feat: add ollama client adapter`
- `feat: add pipeline orchestration and cli`
- `test: add unit and smoke tests`
- `docs: update README outline and architecture plan`

## 7) Troubleshooting
- Mic not detected/permissions (macOS): ensure `system_preferences -> Security & Privacy -> Microphone` allows terminal; list devices via `python -c "import sounddevice as sd; print(sd.query_devices())"`.
- Whisper model download issues: set `HF_HOME`/`XDG_CACHE_HOME`; retry with `--model small`; ensure disk space; offline? pre-download weights elsewhere and point `WHISPER_CACHE`.
- Ollama not running: start `ollama serve`; check `curl http://localhost:11434/api/tags`; ensure model pulled.
- Latency too high: reduce model size (`small.en`), lower duration, set device to `cuda`/`metal`, use `compute_type=int8`.
- Audio format errors: ensure WAV is 16kHz mono PCM16; re-record; validate via `python -c "import soundfile as sf; print(sf.info('file.wav'))"`.

## 8) Future extensions
- TTS provider interface + `DummyTTS` returning fixed string; later add e.g., Piper, Coqui.
- Voice cloning phase: add `VoiceCloneProvider` interface; insert between STT and LLM to transform voiceprint for responses.
- Streaming/chunk transcription: adapt pipeline to stream mic frames -> incremental STT -> partial prints.
- Conversation memory: simple in-memory chat history; later file-backed.
- RAG later: add `Retriever`/`Embedder` adapters; plug into prompt builder before LLM call.

