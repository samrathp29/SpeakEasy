# SpeakEasy - Modular Design (macOS)

> **Platform:** This design is optimized for macOS. See [SETUP_MACOS.md](SETUP_MACOS.md) for installation instructions.

## Core Philosophy
Build a voice-to-text system with independent, swappable modules that communicate through clean interfaces. Each module does one thing well.

---

## Module Structure

```
speakeasy/
├── main.py                 # Orchestrator - wires everything together
├── config/
│   ├── settings.py        # Configuration management
│   └── user_prefs.json    # User preferences, personal dictionary
└── modules/
    ├── hotkey/            # Detects trigger to start/stop dictation
    ├── audio/             # Captures microphone input
    ├── asr/               # Speech-to-text conversion
    ├── llm/               # Text cleanup and formatting
    ├── context/           # Detects active app for context-aware processing
    ├── injection/         # Inserts text into active application
    └── ui/                # Visual feedback (required)
```

---

## Module Breakdown

### 1. **Main Orchestrator** (`main.py`)
**Purpose:** Wire all modules together and manage the pipeline.

**Contains:**
- Event loop
- Module initialization
- Pipeline coordination
- Error handling

**Flow:**
```python
Hotkey pressed → Audio starts → ASR processes → LLM formats → Text injected
```

---

### 2. **Hotkey Module** (`modules/hotkey/`)
**Purpose:** Detect when user wants to dictate.

**Contains:**
- Keyboard listener
- Configurable hotkey binding
- State management (recording on/off)

**Interface:**
```python
on_hotkey_press(callback)   # Trigger when hotkey pressed
on_hotkey_release(callback) # Trigger when hotkey released
```

**Dependencies:** None

---

### 3. **Audio Module** (`modules/audio/`)
**Purpose:** Capture microphone audio.

**Contains:**
- Microphone access
- Audio stream buffering
- Audio format conversion (to WAV/compatible format)

**Interface:**
```python
start_recording()           # Begin capturing audio
stop_recording() → bytes    # Stop and return audio data
get_stream() → AudioStream  # Real-time audio stream
```

**Dependencies:** None

**Tech:** PyAudio, sounddevice, or similar

---

### 4. **ASR Module** (`modules/asr/`)
**Purpose:** Convert audio to raw text.

**Contains:**
- ASR model integration (Whisper, AssemblyAI, etc.)
- Audio preprocessing
- Transcription logic

**Interface:**
```python
transcribe(audio_bytes) → str  # Convert audio to text
transcribe_stream(stream) → str # Real-time transcription
```

**Dependencies:** Audio Module (receives audio data)

**Tech:**
- **API:** Groq API (free tier, runs Whisper Turbo) or Hugging Face Inference API (Distil-Whisper)
- Open-source models: Whisper Large V3 Turbo (MIT license), Distil-Whisper (MIT license)

---

### 5. **Context Module** (`modules/context/`)
**Purpose:** Detect active application for context-aware formatting.

**Contains:**
- OS-specific window detection
- App classification logic
- Context rules mapping

**Interface:**
```python
get_active_app() → str           # Returns app name (e.g., "Slack")
get_app_context() → dict         # Returns context info and rules
```

**Dependencies:** None

**Context Types:**
- Email/Slack → Professional tone
- Messaging → Casual
- Code editor → Technical, preserve syntax
- Notes → Structured

**Tech:**
- **macOS**: AppKit/Quartz (via PyObjC)

---

### 6. **LLM Module** (`modules/llm/`)
**Purpose:** Clean up and format transcribed text.

**Contains:**
- LLM integration (local or API)
- Formatting prompts per context
- Personal dictionary integration
- Style preference application

**Interface:**
```python
format_text(raw_text, context, user_prefs) → str  # Clean and format
apply_style(text, style_rules) → str              # Apply user style
```

**Dependencies:**
- ASR Module (receives raw text)
- Context Module (gets app context)
- Config (gets user preferences)

**Processing Steps:**
1. Remove filler words ("um", "uh", "like")
2. Fix grammar and punctuation
3. Apply context-specific tone
4. Match user's personal style
5. Expand snippets if detected

**Tech:**
- **API:** Google Gemini 2.5 Flash (fast, affordable, excellent for text cleanup)

**Example Prompt Template:**
```
Clean up this speech transcript:
- Remove filler words
- Fix grammar and punctuation
- Context: {app_context}
- Tone: {tone_style}
- User preferences: {user_prefs}

Raw: {raw_text}
```

---

### 7. **Injection Module** (`modules/injection/`)
**Purpose:** Insert formatted text into the active application.

**Contains:**
- Clipboard manipulation
- Keyboard simulation (paste command)
- Direct text insertion (OS-specific APIs)

**Interface:**
```python
inject_text(text) → bool  # Insert text into active app
```

**Dependencies:** None (but needs to run after LLM)

**Implementation:**
- Copy text to clipboard
- Simulate Cmd+V (macOS)
- Alternative: NSPasteboard for more control

**Tech:**
- **macOS**: pyperclip (simple) or NSPasteboard via PyObjC (advanced)
- **Keyboard**: pynput for Cmd+V simulation

---

### 8. **Config Module** (`config/`)
**Purpose:** Manage user settings and preferences.

**Contains:**
- Settings file (JSON)
- API keys (Groq for ASR, Gemini for LLM)
- Personal dictionary
- Snippet library
- Style preferences

**Interface:**
```python
load_config() → dict
save_config(config)
get_user_prefs() → dict
add_to_dictionary(word)
get_snippet(trigger) → str
```

**Dependencies:** Used by multiple modules

**Example `user_prefs.json`:**
```json
{
  "hotkey": "cmd+shift+space",
  "asr_provider": "groq",
  "asr_model": "whisper-large-v3-turbo",
  "llm_provider": "gemini",
  "llm_model": "gemini-2.5-flash",
  "api_keys": {
    "groq_api_key": "your-groq-key",
    "gemini_api_key": "your-gemini-key"
  },
  "personal_dictionary": ["speakeasy", "kubernetes"],
  "snippets": {
    "calendar": "You can book time here: calendly.com/yourlink"
  },
  "style_preferences": {
    "capitalization": "standard",
    "prefer_dashes": true,
    "emoji": false
  }
}
```

---

### 9. **UI Module** (`modules/ui/`) [Optional]
**Purpose:** Provide visual feedback during recording.

**Contains:**
- Status indicator (recording/processing)
- Minimal overlay or menu bar icon
- Notification on completion/error

**Interface:**
```python
show_recording()      # Visual indicator when recording
show_processing()     # Visual indicator when processing
show_complete()       # Brief success notification
show_error(message)   # Error notification
```

**Dependencies:** None

**Tech:** rumps (macOS menu bar - native and recommended)

---

## Module Relationships

### Dependency Graph
```
                    ┌──────────┐
                    │  Config  │
                    └────┬─────┘
                         │
                    (used by all)
                         │
    ┌────────────────────┼────────────────────┐
    │                    │                    │
    ▼                    ▼                    ▼
┌─────────┐         ┌─────────┐         ┌─────────┐
│ Hotkey  │         │ Context │         │   UI    │
└────┬────┘         └────┬────┘         └─────────┘
     │                   │
     │ triggers          │ provides context
     │                   │
     ▼                   │
┌─────────┐              │
│  Audio  │              │
└────┬────┘              │
     │ audio data        │
     │                   │
     ▼                   │
┌─────────┐              │
│   ASR   │              │
└────┬────┘              │
     │ raw text          │
     │                   │
     ▼                   ▼
┌──────────────────────────┐
│          LLM             │
└────────────┬─────────────┘
             │ formatted text
             │
             ▼
       ┌───────────┐
       │ Injection │
       └───────────┘
```

### Communication Flow
1. **Hotkey** triggers **Audio** capture
2. **Audio** sends bytes to **ASR**
3. **ASR** sends raw text to **LLM**
4. **Context** provides app info to **LLM**
5. **Config** provides preferences to **LLM**
6. **LLM** sends formatted text to **Injection**
7. **UI** shows status throughout process

---

## Synthesis (How It All Comes Together)

### Pipeline Execution

```python
# main.py - Simplified orchestration

class SpeakEasy:
    def __init__(self):
        self.config = Config()
        self.hotkey = HotkeyManager(self.config)
        self.audio = AudioCapture(self.config)
        self.asr = ASREngine(self.config)
        self.context = ContextDetector()
        self.llm = LLMProcessor(self.config)
        self.injector = TextInjector()
        self.ui = UIFeedback()

        # Wire hotkey to pipeline
        self.hotkey.on_press(self.start_recording)
        self.hotkey.on_release(self.process_recording)

    def start_recording(self):
        self.ui.show_recording()
        self.audio.start()

    def process_recording(self):
        # 1. Get audio
        audio_data = self.audio.stop()

        # 2. Transcribe
        self.ui.show_processing()
        raw_text = self.asr.transcribe(audio_data)

        # 3. Get context
        app_context = self.context.get_active_app()

        # 4. Format with LLM
        user_prefs = self.config.get_user_prefs()
        formatted_text = self.llm.format_text(
            raw_text,
            app_context,
            user_prefs
        )

        # 5. Inject into app
        success = self.injector.inject_text(formatted_text)

        # 6. Show feedback
        if success:
            self.ui.show_complete()
        else:
            self.ui.show_error("Failed to inject text")

    def run(self):
        print("SpeakEasy running... Press hotkey to dictate.")
        self.hotkey.listen()  # Blocking event loop
```

---

## Module Interfaces (Contracts)

Each module exposes a clean interface. Example:

### ASR Module Interface
```python
# modules/asr/base.py
from abc import ABC, abstractmethod

class ASREngine(ABC):
    @abstractmethod
    def transcribe(self, audio_bytes: bytes) -> str:
        """Convert audio to text"""
        pass

# modules/asr/groq.py
from groq import Groq
import tempfile

class GroqWhisperASR(ASREngine):
    def __init__(self, api_key, model="whisper-large-v3-turbo"):
        self.client = Groq(api_key=api_key)
        self.model = model

    def transcribe(self, audio_bytes: bytes) -> str:
        # Groq requires file upload
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
            temp_audio.write(audio_bytes)
            temp_audio_path = temp_audio.name

        with open(temp_audio_path, "rb") as audio_file:
            transcription = self.client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                response_format="text"
            )

        return transcription

# modules/asr/huggingface.py
import requests

class HuggingFaceASR(ASREngine):
    def __init__(self, api_key, model="distil-whisper/distil-large-v3"):
        self.api_url = f"https://api-inference.huggingface.co/models/{model}"
        self.headers = {"Authorization": f"Bearer {api_key}"}

    def transcribe(self, audio_bytes: bytes) -> str:
        response = requests.post(self.api_url, headers=self.headers, data=audio_bytes)
        return response.json()["text"]
```

This allows **swapping implementations** without changing the main orchestrator.

---

## Key Design Principles

1. **Single Responsibility**: Each module does one thing
2. **Dependency Injection**: Main orchestrator injects dependencies
3. **Interface-based**: Modules communicate through clean interfaces
4. **Swappable Implementations**: Easy to swap ASR/LLM providers
5. **Configuration-driven**: Behavior controlled by config file
6. **Minimal Coupling**: Modules don't directly depend on each other (orchestrator mediates)

---

## Implementation Priority

Build in this order for fastest MVP:

1. **Config** - Set up configuration system first (API keys for Groq + Gemini)
2. **Hotkey** - Get input trigger working
3. **Audio** - Capture audio from microphone
4. **ASR** - Integrate Groq API (Whisper Turbo via API, fast, free tier)
5. **Injection** - Get text insertion working
6. **Main** - Wire these 5 together for basic dictation
7. **LLM** - Add Gemini text cleanup
8. **Context** - Add app detection
9. **UI** - Add visual feedback (last, optional)

---

## Tech Stack (macOS)

### Core Dependencies:
- **ASR**: Groq API (Whisper Large V3 Turbo) - free tier available
- **LLM**: Google Gemini 2.5 Flash - fast and affordable
- **Audio**: sounddevice + scipy
- **Hotkey**: pynput
- **Injection**: pyperclip + pynput keyboard simulation
- **Config**: JSON + python-dotenv

### macOS-Specific:
- **UI**: rumps (menu bar app)
- **Context**: PyObjC (AppKit/Quartz for window detection)
- **Clipboard** (optional): NSPasteboard via PyObjC

### Why This Stack:
- **Groq**: Free tier with Whisper models, extremely fast inference (218x real-time)
- **Gemini**: Excellent text cleanup, generous free tier, low latency
- **No local models**: Lower resource requirements, faster startup
- **Open-source ASR**: Whisper is MIT licensed, well-documented
- **Native macOS**: Uses rumps and PyObjC for native experience

---

## Avoiding Overengineering

**Don't build (yet):**
- ❌ User authentication
- ❌ Cloud sync
- ❌ Web dashboard
- ❌ Analytics/telemetry
- ❌ Multiple user profiles
- ❌ Version control for snippets
- ❌ Plugin system
- ❌ Custom wake word detection

**Keep it simple:**
- ✅ Single user, local config file
- ✅ Direct module imports, no microservices
- ✅ Simple JSON for storage
- ✅ Synchronous pipeline (async only if needed)
- ✅ CLI configuration (edit JSON directly)


**Primary: Whisper Large V3 Turbo via Groq API**
- **Why**: Open-source (MIT), non-Chinese, API-based (not local)
- **Performance**: 7.75% WER, 216x real-time processing
- **Languages**: 99+ multilingual support
- **Cost**: Free tier available on Groq (100,000 tokens/day)
- **Speed**: 6x faster than Whisper Large V3
- **VRAM**: None (API handles compute)
- **License**: MIT (fully open-source)

**Alternative: Distil-Whisper via Hugging Face Inference API**
- **Why**: Even faster, free tier on HF
- **Performance**: ~7.4% WER, 6x faster than Whisper Large V3
- **Languages**: English only
- **Cost**: Free tier on Hugging Face
- **License**: MIT (fully open-source)
- **Trade-off**: English-only vs multilingual

**Why NOT Qwen3-ASR**: Chinese origin (excluded per requirements)