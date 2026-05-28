# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SpeakEasy is a macOS voice-to-text dictation tool that transcribes speech and cleans it up using AI. Users hold `Cmd+Shift+Space`, speak naturally, and SpeakEasy converts their speech into polished text that's automatically inserted into the active application.

**Pipeline**: Hotkey → Audio Capture → ASR (Groq Whisper) → LLM Cleanup (Gemini) → Text Injection

## Running the Application

```bash
# Set required API keys
export GROQ_API_KEY="your-groq-key"
export GEMINI_API_KEY="your-gemini-key"

# Install dependencies
pip install -r requirements.txt

# Run SpeakEasy
python main.py
```

**Get API Keys**:
- Groq: https://console.groq.com/keys (free tier: 100k tokens/day)
- Gemini: https://aistudio.google.com/app/apikey (free tier: 1,500 requests/day)

## Architecture

### Modular Design Philosophy

The codebase uses a modular architecture where each component is independent and swappable. The main orchestrator (`main.py`) wires modules together through clean interfaces.

**Module Structure**:
```
modules/
├── hotkey/      # Detects Cmd+Shift+Space (pynput)
├── audio/       # Captures microphone input (sounddevice)
├── asr/         # Speech-to-text via Groq API (Whisper)
├── llm/         # Text cleanup via Gemini API
├── context/     # Detects active app (macOS AppKit/Quartz)
├── injection/   # Pastes text into active app (pyperclip + pynput)
└── ui/          # Menu bar feedback (rumps)
```

### Data Flow

```python
# Simplified pipeline execution:
1. Hotkey pressed → audio.start_recording()
2. Hotkey released → audio.stop_recording() → audio_bytes
3. asr.transcribe(audio_bytes) → raw_text
4. context.get_active_app() → app_context
5. llm.format_text(raw_text, app_context, user_prefs) → formatted_text
6. injection.inject_text(formatted_text)
```

### Key Technical Decisions

**ASR**: Groq Whisper API (`whisper-large-v3-turbo`)
- Requires file upload (save bytes to temp file first)
- Set `language="en"` and `temperature=0.0` for best results
- Returns raw transcription with filler words intact

**LLM**: Google Gemini API (`gemini-2.5-flash`)
- Use `system_instruction` to define cleanup behavior
- Set `temperature=0.0` for deterministic output
- Build context-aware prompts (email = professional, messages = casual)
- Include personal dictionary in system prompt

**macOS Context Detection**: PyObjC (AppKit/Quartz)
- Gets active app name to adjust LLM tone
- Maps app to context: Slack/Email → professional, Messages → casual, Code → technical

**Text Injection**: pyperclip + pynput
- Copy formatted text to clipboard
- Simulate `Cmd+V` to paste

## Configuration

User settings are stored in `config/user_prefs.json`:

```json
{
  "hotkey": "cmd+shift+space",
  "asr_model": "whisper-large-v3-turbo",
  "llm_model": "gemini-2.5-flash",
  "personal_dictionary": ["speakeasy", "kubernetes"],
  "style_preferences": {
    "capitalization": "standard",
    "prefer_dashes": true,
    "emoji": false
  }
}
```

**Important**: API keys should be in environment variables, NOT in config files.

## Module Interfaces

Each module exposes a clean interface. Example:

```python
# ASR Module
class ASREngine(ABC):
    @abstractmethod
    def transcribe(self, audio_bytes: bytes) -> str:
        """Convert audio to text"""
        pass

# Implementation can be swapped (Groq, HuggingFace, local model)
class GroqWhisperASR(ASREngine):
    def transcribe(self, audio_bytes: bytes) -> str:
        # Save to temp file (Groq requires file upload)
        # Call Groq API
        # Return transcription
```

## Development Workflow

**Implementation Priority** (if building from scratch):
1. Config - Set up API key management
2. Hotkey - Get input trigger working
3. Audio - Capture microphone input
4. ASR - Integrate Groq API
5. Injection - Insert text into active app
6. Main - Wire these together for basic dictation
7. LLM - Add Gemini cleanup
8. Context - Add app-aware formatting
9. UI - Add visual feedback

## Common Patterns

**Context-Aware LLM Prompting**:
```python
# Build different prompts based on active app
if context == "Slack" or context == "Email":
    tone = "professional tone, complete sentences"
elif context == "Messages":
    tone = "casual tone, shorter phrases"
elif context == "Code":
    tone = "preserve technical syntax, variable names"
```

**Personal Dictionary Integration**:
```python
# Add to Gemini system prompt
personal_dict = user_prefs.get("personal_dictionary", [])
system_instruction += f"\n\nAlways spell these correctly: {', '.join(personal_dict)}"
```

**Error Handling**:
- Groq API: `from groq import APIError, RateLimitError`
- Gemini API: `from google.genai import errors`
- If ASR/LLM fails, show error notification via UI module
- Never inject empty/failed text into active app

## macOS-Specific Considerations

**Permissions Required**:
- Microphone: System Preferences → Security & Privacy → Microphone
- Accessibility: System Preferences → Security & Privacy → Accessibility

**Audio Format**: Convert to 16KHz mono WAV before sending to Groq for optimal performance.

**Clipboard Safety**: Always clear clipboard after injection to avoid leaking dictated text.

## Testing Approach

When implementing tests:
- Mock API calls (don't hit real Groq/Gemini APIs in tests)
- Test module interfaces independently
- Test pipeline integration with mock modules
- Test context detection with known app names
- Verify personal dictionary is applied correctly

## Documentation

Detailed API docs are in `docs/`:
- `docs/asr/groq-api.md` - Groq Whisper API usage
- `docs/llm/gemini-api.md` - Gemini text cleanup patterns
- `docs/audio/sounddevice.md` - Audio capture setup
- `docs/hotkey/pynput.md` - Hotkey detection
- `docs/context/macos-appkit-quartz.md` - macOS window detection

Refer to these docs for implementation details and code examples.
