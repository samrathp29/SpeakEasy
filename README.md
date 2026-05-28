# SpeakEasy

> **Voice-to-text dictation for macOS with AI-powered cleanup**

Transform your voice into polished text instantly. Press a hotkey, speak naturally, and SpeakEasy transcribes and cleans up your speech using Groq's Whisper and Google Gemini.

---

## ✨ Features

- 🎤 **Push-to-talk**: Hold `shift` to dictate
- 🚀 **Fast transcription**: Groq Whisper Turbo (216x real-time)
- 🤖 **AI cleanup**: Gemini removes filler words, fixes grammar
- 🎯 **Context-aware**: Adapts tone based on active app (Slack, Messages, Email, etc.)
- 📝 **Auto-injection**: Pastes directly into any app
- 🔒 **Privacy-first**: API-based, no local model downloads
- 🆓 **Free tier**: 100k Groq tokens/day, 1500 Gemini requests/day

---

## 🚀 Quick Start

### Prerequisites
- **macOS 10.14+** (Mojave or later)
- **Python 3.9+**

### Installation

```bash
# Clone the repository
cd ~/Projects
git clone https://github.com/yourusername/speakeasy
cd speakeasy

# Install dependencies
pip install -r requirements.txt

# Set API keys
export GROQ_API_KEY="your-groq-key"
export GEMINI_API_KEY="your-gemini-key"

# Run SpeakEasy
python main.py
```

**📖 Full setup guide:** [SETUP_MACOS.md](SETUP_MACOS.md)

---

## 🎯 Usage

1. **Start SpeakEasy**: `python main.py`
2. **Press and hold** `Cmd+Shift+Space`
3. **Speak** your text
4. **Release** the hotkey
5. ✨ Cleaned text appears in your active app!

### Example

**You say:**
> "um so yeah I think uh we should like meet tomorrow at 3pm you know"

**SpeakEasy types:**
> "I think we should meet tomorrow at 3pm."

---

## 🏗️ Architecture

SpeakEasy uses a modular design with swappable components:

```
Hotkey → Audio → ASR (Groq) → LLM (Gemini) → Text Injection
                       ↓
                   Context Detection
```

**See:** [design.md](design.md) for full architecture details

---

## 📚 Documentation

- **[SETUP_MACOS.md](SETUP_MACOS.md)** - Complete installation guide
- **[design.md](design.md)** - Architecture and module design
- **[docs/](docs/)** - API references for all components
  - [Groq API](docs/asr/groq-api.md)
  - [Gemini API](docs/llm/gemini-api.md)
  - [sounddevice](docs/audio/sounddevice.md)
  - [pynput](docs/hotkey/pynput.md)
  - [rumps](docs/ui/rumps.md)
  - And more...

---

## 🔑 API Keys

### Groq (Speech-to-Text)
1. Visit: https://console.groq.com/keys
2. Create free account
3. Generate API key
4. **Free tier**: 100,000 tokens/day

### Gemini (Text Cleanup)
1. Visit: https://aistudio.google.com/app/apikey
2. Create API key
3. **Free tier**: 1,500 requests/day

---

## ⚙️ Configuration

Edit `config/user_prefs.json`:

```json
{
  "hotkey": "shift",
  "asr_model": "whisper-large-v3-turbo",
  "llm_model": "gemini-2.5-flash",
  "personal_dictionary": ["speakeasy", "kubernetes", "wisprflow"],
  "style_preferences": {
    "capitalization": "standard",
    "prefer_dashes": true,
    "emoji": false
  }
}
```

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| ASR | Groq Whisper Turbo | Speech-to-text |
| LLM | Google Gemini 2.5 Flash | Text cleanup |
| Audio | sounddevice + scipy | Recording |
| Hotkey | pynput | Global shortcuts |
| UI | rumps | macOS menu bar |
| Context | PyObjC (AppKit/Quartz) | Active app detection |

---

## 🐛 Troubleshooting

### Microphone not working
- Grant microphone permissions: **System Preferences → Security & Privacy → Microphone**

### Hotkey not detected
- Grant accessibility permissions: **System Preferences → Security & Privacy → Accessibility**

### API errors
```bash
# Verify keys are set
echo $GROQ_API_KEY
echo $GEMINI_API_KEY
```

**More help:** See [SETUP_MACOS.md - Troubleshooting](SETUP_MACOS.md#troubleshooting)

---

## 📦 Project Structure

```
speakeasy/
├── main.py                 # Entry point
├── config/
│   ├── settings.py        # Config loader
│   └── user_prefs.json    # User settings
├── modules/
│   ├── hotkey/            # Hotkey detection
│   ├── audio/             # Audio capture
│   ├── asr/               # Speech recognition (Groq)
│   ├── llm/               # Text formatting (Gemini)
│   ├── context/           # App detection (macOS)
│   ├── injection/         # Text insertion
│   └── ui/                # Menu bar (rumps)
└── docs/                  # API documentation
```

---

## 🎨 Customization

### Change hotkey
```json
{"hotkey": "shift"}
```

### Add personal dictionary
```json
{"personal_dictionary": ["kubernetes", "speakeasy", "pytest"]}
```

### Context-specific tones
- **Slack/Email**: Professional
- **Messages**: Casual
- **Code editor**: Technical
- **Notes**: Structured

---

## 🤝 Contributing

This is a personal project, but suggestions are welcome! Open an issue to discuss ideas.

---

## 📄 License

MIT License - see LICENSE file for details

---

## 🙏 Credits

Built with:
- [Groq](https://groq.com) - Ultra-fast Whisper inference
- [Google Gemini](https://ai.google.dev/gemini-api) - Text cleanup
- [rumps](https://github.com/jaredks/rumps) - macOS menu bar
- [pynput](https://github.com/moses-palmer/pynput) - Keyboard control

---

**Made with ❤️ for productive dictation on macOS**
