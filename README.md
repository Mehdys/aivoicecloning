# 🎙️ AI Voice Cloning & Desktop Agent

**Are you too lazy to open your own folders?** 😏

Well, you're in luck! This is a **voice-controlled desktop assistant** that clones your voice using ElevenLabs, understands your commands via Gemini AI, and performs macOS actions—all because clicking is *so* 2023.

**Why use your hands when you can just... talk?** 🗣️

(Seriously though, this is actually pretty cool. You can control your Mac entirely with your voice. Open apps, folders, URLs, close windows—all while sitting back and feeling like Tony Stark. Or just being lazy. We don't judge.)

## ✨ Features

- 🎤 **Voice Cloning**: Record and clone your voice using ElevenLabs Instant Voice Cloning
- 🗣️ **Speech-to-Speech Conversation**: Natural voice-to-voice chat with Gemini AI
- 🤖 **Desktop Agent**: Control your Mac with voice commands (open apps, folders, URLs, close windows)
- 🎯 **CLI-First**: Terminal-based interface for maximum control and automation
- 🔒 **Privacy-Focused**: All voice data stored locally; only API calls go to ElevenLabs/Gemini

## 🏗️ Architecture

```mermaid
flowchart TD
    User[👤 User Voice] --> Mic[🎤 Microphone Capture]
    Mic --> STT[ElevenLabs STT]
    STT --> Transcript[📝 Transcript Text]
    Transcript --> LLM[🤖 Gemini LLM]
    LLM --> Plan[JSON Plan<br/>actions + say]
    Plan --> Executor[⚙️ Action Executor]
    Executor --> Actions[macOS Actions<br/>open/focus/close]
    Plan --> TTS[🎵 ElevenLabs TTS]
    TTS --> Voice[🎙️ Cloned Voice Audio]
    Voice --> Playback[🔊 Audio Playback]
    
    style User fill:#e1f5ff
    style LLM fill:#fff4e1
    style Executor fill:#ffe1f5
    style Voice fill:#e1ffe1
```

### Component Overview

- **STT (Speech-to-Text)**: ElevenLabs API for accurate transcription
- **LLM (Large Language Model)**: Google Gemini for understanding intent and generating action plans
- **TTS (Text-to-Speech)**: ElevenLabs API with your cloned voice for natural responses
- **Action Executor**: Safe macOS command execution (open apps/folders/URLs, focus windows, close windows)
- **Voice Registry**: ElevenLabs Instant Voice Cloning for creating custom voices

## 📋 Requirements

- **Python 3.10+**
- **macOS** (for desktop actions; Linux support for basic features)
- **Microphone access** (grant Terminal microphone permissions)
- **API Keys**:
  - `ELEVENLABS_API_KEY` - For STT, TTS, and voice cloning
  - `GEMINI_API_KEY` or `GOOGLE_API_KEY` - For LLM chat

## 🚀 Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd aivoicecloning
```

### 2. Create virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up API keys

Create a `.env` file or export environment variables:

```bash
export ELEVENLABS_API_KEY="your_elevenlabs_key_here"
export GEMINI_API_KEY="your_gemini_key_here"
```

**Note**: `.env` files and `voices/**/voice_id.txt` are gitignored for security.

## 📖 Usage

### Quick Start

1. **Check system readiness**:
   ```bash
   python main.py doctor
   ```

2. **Enroll your voice** (record ~45 seconds):
   ```bash
   python main.py enroll --voice myvoice --seconds 45 --sr 16000 --lang fr
   ```

3. **Clone your voice** (upload to ElevenLabs):
   ```bash
   python main.py clone --voice myvoice
   ```

4. **Test voice cloning**:
   ```bash
   python main.py speak --voice myvoice --text "Hello, this is my cloned voice!" --play
   ```

5. **Start voice-to-voice conversation with desktop control**:
   ```bash
   python main.py converse --voice myvoice --llm-model gemini-2.5-flash-lite --duration 5
   ```

### Command Reference

#### `doctor`
Check system readiness (microphone, API keys, connectivity):
```bash
python main.py doctor
```

#### `enroll`
Record microphone audio to create a voice sample:
```bash
python main.py enroll --voice <name> [--seconds 45] [--sr 16000] [--lang fr]
```

#### `clone`
Create a cloned voice on ElevenLabs from an enrolled sample:
```bash
python main.py clone --voice <name>
```

#### `speak`
Generate speech using your cloned voice:
```bash
python main.py speak --voice <name> --text "Your text here" [--play]
```

#### `stt`
Transcribe a WAV file using ElevenLabs STT:
```bash
python main.py stt --audio path/to/audio.wav [--no-write]
```

#### `converse`
Start a voice-to-voice conversation loop with desktop agent capabilities:
```bash
python main.py converse \
  --voice <name> \
  --llm-model gemini-2.5-flash-lite \
  --duration 5 \
  --sr 16000
```

**Example voice commands**:
- "Ouvre Safari" → Opens Safari
- "Ouvre YouTube" → Opens YouTube in default browser
- "Ouvre le dossier Téléchargements" → Opens Downloads folder
- "Ferme la fenêtre" → Closes the frontmost window
- "Mets Safari devant" → Focuses Safari window

## 📁 Project Structure

```
aivoicecloning/
├── main.py                 # CLI entry point (Typer)
├── core/
│   ├── actions.py          # macOS action executor
│   ├── clone_voice.py      # Voice cloning logic
│   ├── config.py           # Settings & environment
│   ├── conversation.py     # Speech-to-speech loop
│   ├── doctor.py           # System health checks
│   ├── enroll.py           # Voice enrollment
│   ├── exceptions.py       # Custom exceptions
│   ├── paths.py            # Path utilities
│   ├── speak.py            # TTS generation
│   └── stt_cmd.py          # STT transcription
├── engines/
│   ├── stt/
│   │   └── elevenlabs_stt.py    # ElevenLabs STT adapter
│   ├── tts/
│   │   └── elevenlabs_tts.py    # ElevenLabs TTS adapter
│   └── voice/
│       └── elevenlabs_voice.py   # Voice cloning adapter
├── llm/
│   ├── base.py             # LLM provider interface
│   └── gemini_client.py    # Gemini API client
├── utils/
│   ├── audio.py            # Audio capture/playback
│   └── logging.py          # Logging configuration
├── voices/                  # Local voice storage
│   └── <voice_name>/
│       ├── source.wav      # Recorded sample
│       ├── voice_id.txt    # ElevenLabs voice ID (gitignored)
│       └── voice.json      # Metadata
├── out/                     # Generated outputs
│   ├── tts/                # TTS audio files
│   └── stt/                # STT transcripts
└── tests/                   # Unit tests
```

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ELEVENLABS_API_KEY` | ✅ Yes | ElevenLabs API key for STT/TTS/voice cloning |
| `GEMINI_API_KEY` | ✅ Yes | Google Gemini API key (or `GOOGLE_API_KEY`) |
| `LOG_LEVEL` | ❌ No | Logging level (default: `INFO`) |

### Voice Storage

- **Enrolled voices**: `voices/{voice_name}/source.wav`
- **Voice IDs**: `voices/{voice_name}/voice_id.txt` (gitignored)
- **Metadata**: `voices/{voice_name}/voice.json`

### Output Artifacts

- **TTS audio**: `out/tts/{timestamp}_{voice}.wav`
- **STT transcripts**: `out/stt/{timestamp}.txt`

## 🧪 Testing

Run the test suite:

```bash
pytest
```

Tests cover:
- Path and artifact management
- CLI command execution
- Voice cloning workflow
- Audio utilities
- System health checks

## 🛠️ Development

### Adding New Actions

To add new desktop actions, extend `core/actions.py`:

1. Add a new action handler function (e.g., `_new_action()`)
2. Add the action type to the `execute_actions()` dispatcher
3. Update the JSON schema documentation in the function docstring
4. Update the Gemini system prompt in `core/conversation.py` to include the new action type

### Adding New LLM Providers

1. Implement the `LLMProvider` protocol from `llm/base.py`
2. Create a client class (e.g., `llm/new_provider_client.py`)
3. Update `core/conversation.py` to use the new provider

## 📝 License

[Add your license here]

## 🙏 Acknowledgments

- [ElevenLabs](https://elevenlabs.io/) for voice cloning and TTS/STT APIs
- [Google Gemini](https://ai.google.dev/) for LLM capabilities
- [Typer](https://typer.tiangolo.com/) for CLI framework

## 🐛 Troubleshooting

### Microphone not detected
- **macOS**: Grant Terminal microphone permissions in System Preferences > Security & Privacy > Microphone
- Check devices: `python -c "import sounddevice as sd; print(sd.query_devices())"`

### API key errors
- Verify keys are set: `echo $ELEVENLABS_API_KEY` and `echo $GEMINI_API_KEY`
- Check API quotas in ElevenLabs and Google Cloud dashboards

### Voice cloning fails
- Ensure `source.wav` exists in `voices/{voice_name}/`
- Verify audio is valid WAV format (16 kHz mono recommended)
- Check ElevenLabs account has voice cloning quota

### Desktop actions not working
- Ensure you're on macOS (actions use `open` and `osascript`)
- Check Terminal has accessibility permissions (System Preferences > Security & Privacy > Accessibility)

## 📚 Additional Resources

- [ElevenLabs API Documentation](https://docs.elevenlabs.io/)
- [Google Gemini API Documentation](https://ai.google.dev/docs)
- [Typer Documentation](https://typer.tiangolo.com/)

---

**Made with ❤️ for voice-controlled computing**
