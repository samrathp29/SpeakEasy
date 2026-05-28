# SpeakEasy - Step-by-Step Implementation Plan

## Context

This plan outlines the complete implementation of SpeakEasy, a macOS voice-to-text dictation tool. The project currently has comprehensive documentation, architecture design, and API references, but **no Python code has been implemented yet**. This is a greenfield implementation following a modular architecture where each component is independent and swappable.

**Problem/Need:** Users need a fast, accurate voice-to-text tool that automatically cleans up speech (removes filler words, fixes grammar) and context-adapts the tone based on the active application.

**Pipeline:** Hotkey → Audio Capture → ASR (Groq Whisper) → LLM Cleanup (Gemini) → Text Injection

**Implementation Strategy:** Build modules incrementally in dependency order, testing each component before integrating. Start with a minimal working pipeline (hotkey → audio → ASR → injection), then add intelligence (LLM cleanup, context detection, UI feedback).

---

## Module Implementation Order

Following the recommended priority from design.md:

1. **Config Module** - Foundation for API keys and user preferences
2. **Hotkey Module** - Input trigger system
3. **Audio Module** - Microphone recording
4. **ASR Module** - Groq Whisper integration
5. **Injection Module** - Text insertion into apps
6. **Main Orchestrator** - Wire components for basic dictation MVP
7. **LLM Module** - Gemini text cleanup
8. **Context Module** - App-aware formatting
9. **UI Module** - Visual feedback (menu bar)

---

## Step 1: Config Module

**Location:** `config/settings.py` and `config/user_prefs.json`

**Purpose:** Centralized configuration management for API keys, user preferences, personal dictionary, and style settings.

### Implementation Steps:

#### 1.1 Create directory structure
```bash
mkdir -p config
```

#### 1.2 Create `config/user_prefs.json`
```json
{
  "hotkey": "cmd+shift+space",
  "asr_provider": "groq",
  "asr_model": "whisper-large-v3-turbo",
  "llm_provider": "gemini",
  "llm_model": "gemini-2.5-flash",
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

#### 1.3 Create `config/settings.py`
**Functions to implement:**
- `load_config() → dict` - Load user_prefs.json
- `save_config(config: dict)` - Save preferences
- `get_user_prefs() → dict` - Get all user preferences
- `get_api_key(provider: str) → str` - Get API key from environment
- `add_to_dictionary(word: str)` - Add word to personal dictionary
- `get_snippet(trigger: str) → str` - Get snippet expansion
- `validate_config()` - Ensure required keys exist

**Key requirements:**
- API keys MUST come from environment variables (`GROQ_API_KEY`, `GEMINI_API_KEY`)
- Graceful error handling for missing API keys
- JSON validation for user_prefs.json
- Create default config if file doesn't exist

**Reference:** See design.md lines 206-250 for config structure

### Testing:
```python
# Test config loading
from config.settings import load_config, get_api_key

config = load_config()
assert config["hotkey"] == "cmd+shift+space"
assert get_api_key("groq") is not None
```

---

## Step 2: Hotkey Module

**Location:** `modules/hotkey/listener.py`

**Purpose:** Detect when user presses/releases `Cmd+Shift+Space` to trigger dictation.

### Implementation Steps:

#### 2.1 Create directory
```bash
mkdir -p modules/hotkey
touch modules/hotkey/__init__.py
```

#### 2.2 Create `modules/hotkey/listener.py`
**Class:** `HotkeyManager`

**Interface:**
```python
class HotkeyManager:
    def __init__(self, config: dict):
        self.hotkey = config.get("hotkey", "cmd+shift+space")
        self.press_callback = None
        self.release_callback = None
        self.listener = None

    def on_press(self, callback):
        """Register callback for hotkey press"""

    def on_release(self, callback):
        """Register callback for hotkey release"""

    def listen(self):
        """Start listening for hotkey (blocking)"""

    def stop(self):
        """Stop the listener"""
```

**Implementation details:**
- Use `pynput.keyboard.GlobalHotKeys`
- Parse hotkey string ("cmd+shift+space" → `<cmd>+<shift>+<space>`)
- Handle both press and release events
- Thread-safe callback execution
- Graceful shutdown on KeyboardInterrupt

**Reference:** `docs/hotkey/pynput.md` for implementation examples

### Testing:
```python
# Manual test script
from modules.hotkey.listener import HotkeyManager

def on_press():
    print("✓ Hotkey PRESSED")

def on_release():
    print("✓ Hotkey RELEASED")

manager = HotkeyManager({"hotkey": "cmd+shift+space"})
manager.on_press(on_press)
manager.on_release(on_release)
print("Press Cmd+Shift+Space to test (Ctrl+C to exit)")
manager.listen()
```

---

## Step 3: Audio Module

**Location:** `modules/audio/capture.py`

**Purpose:** Capture microphone audio while hotkey is held, return audio bytes when released.

### Implementation Steps:

#### 3.1 Create directory
```bash
mkdir -p modules/audio
touch modules/audio/__init__.py
```

#### 3.2 Create `modules/audio/capture.py`
**Class:** `AudioCapture`

**Interface:**
```python
class AudioCapture:
    def __init__(self, config: dict):
        self.sample_rate = 16000  # Groq requires 16KHz
        self.channels = 1  # Mono
        self.dtype = 'int16'
        self.audio_buffer = []
        self.stream = None

    def start(self):
        """Begin capturing audio from microphone"""

    def stop(self) → bytes:
        """Stop recording and return WAV audio bytes"""

    def _audio_callback(self, indata, frames, time, status):
        """Callback for sounddevice stream"""
```

**Implementation details:**
- Use `sounddevice.InputStream` with callback
- Buffer audio chunks during recording
- On stop: convert buffer to WAV format using `scipy.io.wavfile`
- Return bytes (not file path) for flexibility
- Handle microphone permission errors gracefully
- Set `blocksize=4096` to prevent overflow

**Audio format requirements:**
- Sample rate: 16000 Hz (optimal for Groq)
- Channels: 1 (mono)
- Dtype: int16
- Output format: WAV (bytes)

**Reference:**
- `docs/audio/sounddevice.md` for recording setup
- `docs/audio/scipy-io-wavfile.md` for WAV conversion

### Testing:
```python
# Test audio recording
from modules.audio.capture import AudioCapture

audio = AudioCapture({})
print("Recording for 2 seconds...")
audio.start()
time.sleep(2)
audio_bytes = audio.stop()
print(f"✓ Recorded {len(audio_bytes)} bytes")

# Save to file to verify
with open("test.wav", "wb") as f:
    f.write(audio_bytes)
print("✓ Saved to test.wav - play it to verify!")
```

---

## Step 4: ASR Module

**Location:** `modules/asr/groq_whisper.py`

**Purpose:** Convert audio bytes to raw text transcription using Groq Whisper API.

### Implementation Steps:

#### 4.1 Create directory and base interface
```bash
mkdir -p modules/asr
touch modules/asr/__init__.py
```

#### 4.2 Create `modules/asr/base.py` (abstract interface)
```python
from abc import ABC, abstractmethod

class ASREngine(ABC):
    @abstractmethod
    def transcribe(self, audio_bytes: bytes) -> str:
        """Convert audio bytes to text"""
        pass
```

#### 4.3 Create `modules/asr/groq_whisper.py`
**Class:** `GroqWhisperASR(ASREngine)`

**Interface:**
```python
class GroqWhisperASR(ASREngine):
    def __init__(self, api_key: str, model: str = "whisper-large-v3-turbo"):
        self.client = Groq(api_key=api_key)
        self.model = model

    def transcribe(self, audio_bytes: bytes) -> str:
        """
        Convert audio bytes to text via Groq API.

        Steps:
        1. Save audio_bytes to temporary WAV file (Groq requires file upload)
        2. Upload file to Groq API
        3. Return transcription text
        4. Clean up temp file
        """
```

**Implementation details:**
- Use `tempfile.NamedTemporaryFile(suffix=".wav", delete=False)`
- API call: `client.audio.transcriptions.create(model=..., file=..., response_format="text")`
- Set `language="en"` and `temperature=0.0` for best results
- Handle errors: `groq.APIError`, `groq.RateLimitError`
- Always delete temp file in finally block
- Return raw text (with filler words - LLM will clean later)

**Reference:** `docs/asr/groq-api.md` for complete implementation

### Testing:
```python
# Test transcription with sample audio
from modules.asr.groq_whisper import GroqWhisperASR
from modules.audio.capture import AudioCapture
import os

api_key = os.environ["GROQ_API_KEY"]
asr = GroqWhisperASR(api_key)

# Record test audio
audio_capture = AudioCapture({})
print("Say something for 3 seconds...")
audio_capture.start()
time.sleep(3)
audio_bytes = audio_capture.stop()

# Transcribe
text = asr.transcribe(audio_bytes)
print(f"✓ Transcription: {text}")
```

---

## Step 5: Injection Module

**Location:** `modules/injection/clipboard_paste.py`

**Purpose:** Insert formatted text into the active application via clipboard + Cmd+V simulation.

### Implementation Steps:

#### 5.1 Create directory
```bash
mkdir -p modules/injection
touch modules/injection/__init__.py
```

#### 5.2 Create `modules/injection/clipboard_paste.py`
**Class:** `TextInjector`

**Interface:**
```python
class TextInjector:
    def __init__(self):
        self.keyboard = Controller()  # pynput keyboard controller

    def inject_text(self, text: str) → bool:
        """
        Insert text into active application.

        Steps:
        1. Copy text to clipboard
        2. Simulate Cmd+V to paste
        3. Clear clipboard (optional, for privacy)
        4. Return success status
        """
```

**Implementation details:**
- Use `pyperclip.copy(text)` to copy to clipboard
- Use `pynput.keyboard.Controller` to simulate Cmd+V
- Add small delay (0.1s) after copy before paste
- Handle clipboard errors gracefully
- Optional: Clear clipboard after paste for privacy
- Return True on success, False on failure

**macOS-specific:**
- Cmd+V = `keyboard.press(Key.cmd)` + `keyboard.press('v')` + release both

**Reference:**
- `docs/injection/pyperclip.md` for clipboard operations
- `docs/injection/macos-nspasteboard.md` for advanced clipboard control

### Testing:
```python
# Test text injection
from modules.injection.clipboard_paste import TextInjector

injector = TextInjector()
print("Text will be injected in 3 seconds - switch to any app!")
time.sleep(3)
success = injector.inject_text("Hello from SpeakEasy!")
print(f"✓ Injection {'succeeded' if success else 'failed'}")
```

---

## Step 6: Main Orchestrator (MVP)

**Location:** `main.py`

**Purpose:** Wire all modules together into a working dictation pipeline (without LLM/context initially).

### Implementation Steps:

#### 6.1 Create `main.py`
**Class:** `SpeakEasy`

**MVP Pipeline:**
```
Hotkey pressed → Start audio recording
Hotkey released → Stop recording → Transcribe via ASR → Inject text
```

**Structure:**
```python
class SpeakEasy:
    def __init__(self):
        # Load config
        self.config = load_config()

        # Initialize modules
        self.hotkey = HotkeyManager(self.config)
        self.audio = AudioCapture(self.config)
        self.asr = GroqWhisperASR(
            api_key=get_api_key("groq"),
            model=self.config["asr_model"]
        )
        self.injector = TextInjector()

        # Wire hotkey callbacks
        self.hotkey.on_press(self.start_recording)
        self.hotkey.on_release(self.process_recording)

    def start_recording(self):
        """Called when hotkey pressed"""
        print("🎤 Recording...")
        self.audio.start()

    def process_recording(self):
        """Called when hotkey released"""
        try:
            # Get audio
            audio_bytes = self.audio.stop()
            print("⏳ Transcribing...")

            # Transcribe
            text = self.asr.transcribe(audio_bytes)
            print(f"📝 Text: {text}")

            # Inject
            success = self.injector.inject_text(text)
            if success:
                print("✅ Text injected!")
            else:
                print("❌ Injection failed")

        except Exception as e:
            print(f"❌ Error: {e}")

    def run(self):
        print("SpeakEasy running... Press Cmd+Shift+Space to dictate.")
        self.hotkey.listen()

if __name__ == "__main__":
    app = SpeakEasy()
    app.run()
```

**Error handling:**
- Catch and log all exceptions in `process_recording()`
- Never crash on API errors
- Show user-friendly error messages

**Testing:**
1. Run `python main.py`
2. Press and hold `Cmd+Shift+Space`
3. Speak a sentence
4. Release hotkey
5. Verify text appears in active app

---

## Step 7: LLM Module

**Location:** `modules/llm/gemini_formatter.py`

**Purpose:** Clean up raw ASR transcription - remove filler words, fix grammar, apply context-aware formatting.

### Implementation Steps:

#### 7.1 Create directory and base interface
```bash
mkdir -p modules/llm
touch modules/llm/__init__.py
```

#### 7.2 Create `modules/llm/base.py`
```python
from abc import ABC, abstractmethod

class LLMProcessor(ABC):
    @abstractmethod
    def format_text(self, raw_text: str, context: dict, user_prefs: dict) -> str:
        """Clean and format transcribed text"""
        pass
```

#### 7.3 Create `modules/llm/gemini_formatter.py`
**Class:** `GeminiFormatter(LLMProcessor)`

**Interface:**
```python
class GeminiFormatter(LLMProcessor):
    def __init__(self, api_key: str, model: str = "gemini-2.5-flash"):
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def format_text(self, raw_text: str, context: dict, user_prefs: dict) -> str:
        """
        Clean up transcribed text using Gemini.

        Steps:
        1. Build system instruction based on context and preferences
        2. Build prompt with raw text
        3. Call Gemini API
        4. Return formatted text
        """
```

**System instruction template:**
```python
def _build_system_instruction(self, context: dict, user_prefs: dict) -> str:
    """Build context-aware system instruction"""

    instruction = """You are a text formatting assistant. Clean up speech transcriptions:
    - Remove filler words (um, uh, like, you know)
    - Fix grammar and punctuation
    - Make it natural and readable
    - Do not add information not in the original
    """

    # Add context-specific tone
    app_name = context.get("app_name", "")
    if app_name in ["Slack", "Mail", "Outlook"]:
        instruction += "\n- Use professional tone with complete sentences"
    elif app_name in ["Messages", "WhatsApp"]:
        instruction += "\n- Use casual tone, shorter phrases OK"
    elif app_name in ["Code", "VSCode", "Terminal"]:
        instruction += "\n- Preserve technical syntax and variable names"

    # Add personal dictionary
    personal_dict = user_prefs.get("personal_dictionary", [])
    if personal_dict:
        instruction += f"\n- Always spell these correctly: {', '.join(personal_dict)}"

    # Add style preferences
    style = user_prefs.get("style_preferences", {})
    if style.get("prefer_dashes"):
        instruction += "\n- Use dashes instead of parentheses for asides"
    if not style.get("emoji", False):
        instruction += "\n- Do not add emojis"

    return instruction
```

**API call:**
```python
response = self.client.models.generate_content(
    model=self.model,
    contents=f"Clean up this transcript:\n\n{raw_text}",
    config={
        "system_instruction": system_instruction,
        "temperature": 0.0  # Deterministic output
    }
)
return response.text
```

**Reference:** `docs/llm/gemini-api.md` for complete implementation

### Testing:
```python
# Test text cleanup
from modules.llm.gemini_formatter import GeminiFormatter

formatter = GeminiFormatter(os.environ["GEMINI_API_KEY"])

raw = "um so yeah I think uh we should like meet tomorrow at 3pm you know"
context = {"app_name": "Slack"}
prefs = {"personal_dictionary": ["speakeasy"]}

cleaned = formatter.format_text(raw, context, prefs)
print(f"Raw: {raw}")
print(f"Cleaned: {cleaned}")
# Expected: "I think we should meet tomorrow at 3pm."
```

### Integration into main.py:
```python
# In __init__:
self.llm = GeminiFormatter(
    api_key=get_api_key("gemini"),
    model=self.config["llm_model"]
)

# In process_recording (after transcription):
# Format with LLM
formatted_text = self.llm.format_text(
    raw_text=text,
    context={},  # Empty for now, will add context module next
    user_prefs=self.config
)
print(f"✨ Formatted: {formatted_text}")

# Inject formatted text instead of raw
success = self.injector.inject_text(formatted_text)
```

---

## Step 8: Context Module

**Location:** `modules/context/macos_detector.py`

**Purpose:** Detect the active macOS application to provide context for LLM formatting.

### Implementation Steps:

#### 8.1 Create directory
```bash
mkdir -p modules/context
touch modules/context/__init__.py
```

#### 8.2 Create `modules/context/macos_detector.py`
**Class:** `ContextDetector`

**Interface:**
```python
class ContextDetector:
    def __init__(self):
        # Map app bundle IDs/names to context types
        self.app_mapping = {
            "Slack": "professional",
            "Mail": "professional",
            "Outlook": "professional",
            "Messages": "casual",
            "WhatsApp": "casual",
            "Code": "technical",
            "VSCode": "technical",
            "Terminal": "technical",
            "iTerm": "technical",
        }

    def get_active_app(self) -> str:
        """Get name of active macOS application"""

    def get_app_context(self) -> dict:
        """
        Get context information about active app.

        Returns:
            {
                "app_name": "Slack",
                "context_type": "professional",
                "tone": "professional tone, complete sentences"
            }
        """
```

**Implementation using PyObjC:**
```python
from AppKit import NSWorkspace

def get_active_app(self) -> str:
    """Get active application name using macOS AppKit"""
    workspace = NSWorkspace.sharedWorkspace()
    active_app = workspace.activeApplication()
    return active_app.get('NSApplicationName', 'Unknown')
```

**Context mapping:**
```python
def get_app_context(self) -> dict:
    app_name = self.get_active_app()
    context_type = self.app_mapping.get(app_name, "general")

    # Define tone based on context
    tone_mapping = {
        "professional": "professional tone, complete sentences",
        "casual": "casual tone, shorter phrases OK",
        "technical": "preserve technical syntax, variable names",
        "general": "neutral tone"
    }

    return {
        "app_name": app_name,
        "context_type": context_type,
        "tone": tone_mapping[context_type]
    }
```

**Reference:** `docs/context/macos-appkit-quartz.md` for implementation details

### Testing:
```python
# Test context detection
from modules.context.macos_detector import ContextDetector

detector = ContextDetector()

# Switch to different apps and test
for i in range(3):
    input(f"Switch to an app and press Enter (test {i+1}/3)...")
    context = detector.get_app_context()
    print(f"App: {context['app_name']}")
    print(f"Context: {context['context_type']}")
    print(f"Tone: {context['tone']}\n")
```

### Integration into main.py:
```python
# In __init__:
self.context = ContextDetector()

# In process_recording (before LLM formatting):
app_context = self.context.get_app_context()
print(f"📱 App: {app_context['app_name']} ({app_context['context_type']})")

formatted_text = self.llm.format_text(
    raw_text=text,
    context=app_context,  # Now with real context!
    user_prefs=self.config
)
```

**Note:** Requires Accessibility permissions - remind user in error message if detection fails.

---

## Step 9: UI Module

**Location:** `modules/ui/menu_bar.py`

**Purpose:** Provide visual feedback via macOS menu bar icon showing recording/processing status.

### Implementation Steps:

#### 9.1 Create directory
```bash
mkdir -p modules/ui
touch modules/ui/__init__.py
```

#### 9.2 Create `modules/ui/menu_bar.py`
**Class:** `UIFeedback`

**Interface:**
```python
class UIFeedback:
    def __init__(self, app_name: str = "SpeakEasy"):
        self.app = rumps.App(app_name, "🎤")
        self.app.menu = ["Quit"]

    def show_recording(self):
        """Show recording indicator"""
        self.app.title = "🔴"  # Red dot = recording

    def show_processing(self):
        """Show processing indicator"""
        self.app.title = "⏳"  # Hourglass = processing

    def show_complete(self):
        """Show success and return to idle"""
        self.app.title = "✅"  # Checkmark
        rumps.Timer(lambda _: self.show_idle(), 1).start()  # Back to idle after 1s

    def show_error(self, message: str):
        """Show error notification"""
        rumps.notification(
            title="SpeakEasy Error",
            subtitle="",
            message=message
        )
        self.app.title = "❌"
        rumps.Timer(lambda _: self.show_idle(), 2).start()

    def show_idle(self):
        """Show idle state"""
        self.app.title = "🎤"  # Microphone = ready

    def run(self):
        """Start menu bar app (blocking)"""
        self.app.run()
```

**Integration challenges:**
- `rumps.App.run()` is blocking and takes over the main loop
- Need to run hotkey listener in separate thread
- Or use `rumps.Timer` to poll hotkey state

**Solution: Run hotkey in background thread**
```python
# In main.py
import threading

class SpeakEasy:
    def __init__(self):
        # ... existing init ...
        self.ui = UIFeedback()

    def run(self):
        # Run hotkey listener in background thread
        hotkey_thread = threading.Thread(target=self.hotkey.listen, daemon=True)
        hotkey_thread.start()

        # Run UI in main thread (required by macOS)
        print("SpeakEasy running in menu bar...")
        self.ui.run()
```

**Update callbacks to use UI:**
```python
def start_recording(self):
    self.ui.show_recording()
    self.audio.start()

def process_recording(self):
    try:
        # ... existing code ...
        self.ui.show_processing()
        # ... transcription and formatting ...
        self.ui.show_complete()
    except Exception as e:
        self.ui.show_error(str(e))
```

**Reference:** `docs/ui/rumps.md` for complete implementation

### Testing:
```python
# Test menu bar UI
from modules.ui.menu_bar import UIFeedback
import time

ui = UIFeedback()

# Test in background
def test_states():
    time.sleep(2)
    ui.show_recording()
    time.sleep(2)
    ui.show_processing()
    time.sleep(2)
    ui.show_complete()
    time.sleep(2)
    ui.show_error("Test error")

threading.Thread(target=test_states, daemon=True).start()
ui.run()
```

---

## Step 10: Error Handling & Edge Cases

### 10.1 API Error Handling

**Groq API errors:**
```python
from groq import APIError, RateLimitError

try:
    text = self.asr.transcribe(audio_bytes)
except RateLimitError:
    self.ui.show_error("Groq rate limit exceeded. Try again later.")
    return
except APIError as e:
    self.ui.show_error(f"Groq API error: {e}")
    return
```

**Gemini API errors:**
```python
from google.genai import errors

try:
    formatted = self.llm.format_text(text, context, prefs)
except errors.ClientError as e:
    self.ui.show_error(f"Gemini API error: {e}")
    # Fallback: use raw transcription
    formatted = text
```

### 10.2 Empty/Short Audio Handling

```python
# In process_recording():
if len(audio_bytes) < 1000:  # Less than ~0.06 seconds
    print("⚠️ Audio too short, ignoring")
    self.ui.show_idle()
    return
```

### 10.3 Clipboard Safety

```python
# In TextInjector.inject_text():
original_clipboard = pyperclip.paste()  # Save original
try:
    pyperclip.copy(text)
    # ... paste ...
finally:
    # Optionally restore original clipboard
    # pyperclip.copy(original_clipboard)
    pass
```

### 10.4 Permission Errors

```python
# Check for microphone permission
try:
    audio.start()
except Exception as e:
    if "permission" in str(e).lower():
        print("❌ Microphone permission denied")
        print("→ Go to System Preferences → Security & Privacy → Microphone")
```

---

## Step 11: Testing & Verification

### 11.1 Unit Tests (Optional but Recommended)

Create `tests/` directory with mocked tests:

```bash
mkdir -p tests
```

**Test ASR module:**
```python
# tests/test_asr.py
def test_groq_transcribe():
    # Mock Groq API response
    with patch('groq.Groq') as mock_groq:
        mock_groq.return_value.audio.transcriptions.create.return_value = "test output"

        asr = GroqWhisperASR("fake-key")
        result = asr.transcribe(b"fake audio")

        assert result == "test output"
```

**Test LLM module:**
```python
# tests/test_llm.py
def test_gemini_format():
    with patch('google.genai.Client') as mock_client:
        mock_client.return_value.models.generate_content.return_value.text = "cleaned text"

        llm = GeminiFormatter("fake-key")
        result = llm.format_text("um test", {}, {})

        assert result == "cleaned text"
```

### 11.2 Integration Test

**Full pipeline test:**
```python
# tests/test_integration.py
def test_full_pipeline():
    """Test complete flow: audio → ASR → LLM → injection"""

    # 1. Create test audio file
    # 2. Mock API responses
    # 3. Run pipeline
    # 4. Verify text was copied to clipboard
```

### 11.3 Manual Testing Checklist

- [ ] Run `python main.py` without errors
- [ ] Menu bar icon appears
- [ ] Press Cmd+Shift+Space, icon changes to 🔴
- [ ] Speak "um hello this is a test you know"
- [ ] Release hotkey, icon changes to ⏳
- [ ] Text appears in active app: "Hello, this is a test."
- [ ] Test in different apps (Slack, Messages, VSCode)
- [ ] Verify tone adapts based on app context
- [ ] Test personal dictionary (add "kubernetes", say it, verify spelling)
- [ ] Test error handling (disconnect internet, verify error notification)
- [ ] Test with very short audio (< 1 second)
- [ ] Test with background noise

---

## Critical Files to Modify

1. **New file:** `config/settings.py` - Configuration loader
2. **New file:** `config/user_prefs.json` - User settings
3. **New file:** `modules/hotkey/listener.py` - Hotkey detection
4. **New file:** `modules/audio/capture.py` - Audio recording
5. **New file:** `modules/asr/base.py` - ASR interface
6. **New file:** `modules/asr/groq_whisper.py` - Groq implementation
7. **New file:** `modules/llm/base.py` - LLM interface
8. **New file:** `modules/llm/gemini_formatter.py` - Gemini implementation
9. **New file:** `modules/context/macos_detector.py` - App detection
10. **New file:** `modules/injection/clipboard_paste.py` - Text insertion
11. **New file:** `modules/ui/menu_bar.py` - Menu bar UI
12. **New file:** `main.py` - Main orchestrator

**All files are new** - no existing code to modify.

---

## Verification Plan

### End-to-End Test:

1. **Setup:**
   ```bash
   # Install dependencies
   pip install -r requirements.txt

   # Set API keys
   export GROQ_API_KEY="your-key"
   export GEMINI_API_KEY="your-key"
   ```

2. **Run application:**
   ```bash
   python main.py
   ```

3. **Verify startup:**
   - Menu bar shows 🎤 icon
   - Terminal shows "SpeakEasy running in menu bar..."

4. **Test basic dictation:**
   - Open TextEdit (or any app)
   - Press and hold `Cmd+Shift+Space`
   - Menu bar icon changes to 🔴
   - Speak: "Hello world"
   - Release hotkey
   - Icon changes to ⏳ then ✅
   - Text "Hello world." appears in TextEdit

5. **Test filler word removal:**
   - Speak: "um so yeah I think we should uh meet tomorrow"
   - Verify output: "I think we should meet tomorrow."

6. **Test context awareness:**
   - Open Slack → speak casually → verify professional output
   - Open Messages → speak → verify casual output remains casual
   - Open VSCode → speak technical terms → verify preservation

7. **Test personal dictionary:**
   - Add "kubernetes" to config
   - Speak: "we use cooper netties" (intentionally mispronounce)
   - Verify ASR might mishear but LLM corrects to "kubernetes"

8. **Test error scenarios:**
   - Disconnect internet → trigger dictation → verify error notification
   - Press hotkey for < 0.5s → verify ignored gracefully
   - Test with background noise → verify still works

9. **Performance check:**
   - Measure latency: release hotkey → text appears
   - Target: < 3 seconds for typical 5-second speech
   - Groq: ~0.5s, Gemini: ~1s, total overhead: ~1.5s

### Success Criteria:

✅ Application starts without errors
✅ Hotkey triggers recording
✅ Audio is captured and transcribed
✅ Text is cleaned and formatted
✅ Text is injected into active app
✅ Context-aware formatting works
✅ Personal dictionary is applied
✅ Error handling is graceful
✅ Menu bar UI provides clear feedback

---

## Additional Enhancements (Future)

After core implementation is complete and tested:

1. **Keyboard shortcut customization** - Allow user to change hotkey
2. **Snippet expansion** - Detect trigger phrases and expand to full text
3. **Multiple language support** - Extend beyond English
4. **Local LLM option** - Add Ollama integration for offline use
5. **Preferences GUI** - Simple UI to edit config without JSON
6. **Statistics tracking** - Count dictations, measure time saved
7. **Keyboard indicator light** - System-wide indicator for recording state

These are **NOT** required for MVP but could be added incrementally.

---

## Summary

This plan implements SpeakEasy from scratch following the modular architecture. Each step builds on the previous one, allowing for incremental testing. The implementation follows the recommended priority from design.md:

**MVP (Steps 1-6):** Config → Hotkey → Audio → ASR → Injection → Main
**Intelligence (Steps 7-8):** LLM cleanup → Context detection
**Polish (Step 9):** Menu bar UI

Total estimated implementation time: **8-12 hours** for a skilled Python developer with all documentation and API references already provided.
