# SpeakEasy - macOS Setup Guide

## System Requirements
- **macOS 10.14+** (Mojave or later)
- **Python 3.9+**
- **Microphone access** (will prompt on first use)
- **Accessibility permissions** (for context detection)

---

## Installation

### 1. Install Python Dependencies

```bash
# Core dependencies
pip install groq google-genai sounddevice scipy pynput pyperclip

# macOS-specific (UI and context detection)
pip install rumps pyobjc-framework-Cocoa pyobjc-framework-Quartz
```

**One-line install:**
```bash
pip install groq google-genai sounddevice scipy pynput pyperclip rumps pyobjc-framework-Cocoa pyobjc-framework-Quartz
```

Or use requirements file:
```bash
pip install -r requirements.txt
```

---

## 2. API Keys

### Get Your API Keys

1. **Groq API** (ASR - Speech-to-Text)
   - Visit: https://console.groq.com/keys
   - Create free account
   - Generate API key
   - Free tier: 100,000 tokens/day

2. **Gemini API** (LLM - Text Cleanup)
   - Visit: https://aistudio.google.com/app/apikey
   - Create API key
   - Free tier: 1,500 requests/day

### Set Environment Variables

Add to your `~/.zshrc` or `~/.bash_profile`:

```bash
export GROQ_API_KEY="your-groq-api-key-here"
export GEMINI_API_KEY="your-gemini-api-key-here"
```

Reload shell:
```bash
source ~/.zshrc  # or source ~/.bash_profile
```

**Or** create `.env` file in project root:
```bash
GROQ_API_KEY=your-groq-api-key-here
GEMINI_API_KEY=your-gemini-api-key-here
```

---

## 3. macOS Permissions

### Microphone Access
- Automatically requested on first audio recording
- **Allow** when prompted

### Accessibility Permissions (Required for Context Detection)

If using context-aware formatting, grant accessibility access:

1. Open **System Preferences**
2. Go to **Security & Privacy** → **Privacy** → **Accessibility**
3. Click the lock icon (🔒) and enter your password
4. Click **+** and add:
   - **Terminal** (if running from terminal)
   - **Python** (if running as script)
   - **SpeakEasy.app** (if using standalone app)
5. Check the checkbox to enable

**Screenshot:**
```
System Preferences → Security & Privacy → Privacy → Accessibility
[✓] Terminal.app
[✓] Python
```

---

## 4. Configuration

Create `config/user_prefs.json`:

```json
{
  "hotkey": "cmd+shift+space",
  "asr_provider": "groq",
  "asr_model": "whisper-large-v3-turbo",
  "llm_provider": "gemini",
  "llm_model": "gemini-2.5-flash",
  "personal_dictionary": ["speakeasy", "kubernetes", "pytest"],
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

## 5. Test Installation

### Test Audio Recording
```python
import sounddevice as sd

# Record 2 seconds
print("Recording...")
audio = sd.rec(2 * 16000, samplerate=16000, channels=1, dtype='int16', blocking=True)
print("✓ Audio recording works!")
```

### Test Groq API
```python
from groq import Groq

client = Groq()  # Uses GROQ_API_KEY env var
print("✓ Groq API connected!")
```

### Test Gemini API
```python
from google import genai

client = genai.Client()  # Uses GEMINI_API_KEY env var
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Say hello"
)
print(f"✓ Gemini API connected: {response.text}")
```

### Test Hotkey Detection
```python
from pynput import keyboard

print("Press Cmd+Shift+Space (or Ctrl+C to exit)")

def on_activate():
    print("✓ Hotkey detected!")

with keyboard.GlobalHotKeys({
    '<cmd>+<shift>+<space>': on_activate
}) as h:
    h.join()
```

---

## 6. Run SpeakEasy

```bash
cd /Users/samrath/Projects/speakeasy
python main.py
```

**Expected output:**
```
SpeakEasy starting...
✓ Groq API initialized
✓ Gemini API initialized
✓ Audio capture ready
✓ Hotkey listener started (Cmd+Shift+Space)
🎤 SpeakEasy running... Press hotkey to dictate.
```

---

## Usage

1. **Activate dictation**: Press `Cmd+Shift+Space`
2. **Speak** while holding the hotkey
3. **Release** when done speaking
4. SpeakEasy will:
   - 🎤 Transcribe your speech (Groq Whisper)
   - 🤖 Clean up the text (Gemini)
   - ⌨️ Insert into active app

---

## Troubleshooting

### "Module not found: AppKit"
```bash
pip install pyobjc-framework-Cocoa
```

### "Permission denied" (Microphone)
- Go to: **System Preferences → Security & Privacy → Privacy → Microphone**
- Add and enable your Terminal/Python/App

### "Permission denied" (Accessibility)
- Go to: **System Preferences → Security & Privacy → Privacy → Accessibility**
- Add and enable your Terminal/Python/App

### "Hotkey not detected"
- Make sure app has Accessibility permissions
- Try restarting terminal/app after granting permissions

### "Groq API Error: 401 Unauthorized"
```bash
# Verify API key is set
echo $GROQ_API_KEY

# If empty, add to ~/.zshrc and reload
export GROQ_API_KEY="your-key"
source ~/.zshrc
```

### "Audio input overflow"
```python
# Increase blocksize in sounddevice
stream = sd.InputStream(blocksize=4096)
```

---

## Dependencies Summary

| Package | Purpose | Size | Required |
|---------|---------|------|----------|
| `groq` | ASR API | ~50KB | ✅ Yes |
| `google-genai` | LLM API | ~200KB | ✅ Yes |
| `sounddevice` | Audio recording | ~100KB | ✅ Yes |
| `scipy` | WAV file handling | ~30MB | ✅ Yes |
| `pynput` | Hotkey detection | ~100KB | ✅ Yes |
| `pyperclip` | Clipboard access | ~20KB | ✅ Yes |
| `rumps` | Menu bar UI | ~50KB | ⚠️ Optional (UI) |
| `pyobjc-framework-Cocoa` | macOS APIs | ~5MB | ⚠️ Optional (Context) |
| `pyobjc-framework-Quartz` | Window detection | ~2MB | ⚠️ Optional (Context) |

**Total:** ~40MB (with all optional packages)

---

## Next Steps

1. ✅ Install dependencies
2. ✅ Set API keys
3. ✅ Grant permissions
4. ✅ Test components
5. 🚀 Run SpeakEasy!

---

## Building Standalone App (Optional)

To create a `.app` bundle:

```bash
pip install py2app

# Create setup.py (see docs/BUILD.md for details)
python setup.py py2app

# Your app will be in: dist/SpeakEasy.app
```

---

## Resources

- **Groq Docs**: [docs/asr/groq-api.md](docs/asr/groq-api.md)
- **Gemini Docs**: [docs/llm/gemini-api.md](docs/llm/gemini-api.md)
- **Audio Setup**: [docs/audio/sounddevice.md](docs/audio/sounddevice.md)
- **Hotkeys**: [docs/hotkey/pynput.md](docs/hotkey/pynput.md)
- **Menu Bar**: [docs/ui/rumps.md](docs/ui/rumps.md)

---

**Need help?** Check the [troubleshooting section](#troubleshooting) or open an issue.
