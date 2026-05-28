# Groq API - Speech-to-Text

## Overview
Groq provides fast speech-to-text transcription using Whisper models via OpenAI-compatible endpoints.

## Installation
```bash
pip install groq
```

## Authentication
Set your API key as an environment variable:
```bash
export GROQ_API_KEY="your-api-key"
```

Or pass it directly to the client:
```python
from groq import Groq
client = Groq(api_key="your-api-key")
```

## Available Models

| Model | Cost/Hour | Languages | Speed | WER | Translation |
|-------|-----------|-----------|-------|-----|-------------|
| `whisper-large-v3-turbo` | $0.04 | Multilingual | 216x RT | 12% | No |
| `whisper-large-v3` | $0.111 | Multilingual | 189x RT | 10.3% | Yes |

**Recommendation**: Use `whisper-large-v3-turbo` for best price/performance.

## Transcription API

### Basic Usage
```python
from groq import Groq

client = Groq()

with open("audio.wav", "rb") as file:
    transcription = client.audio.transcriptions.create(
        file=file,
        model="whisper-large-v3-turbo",
        response_format="text",  # or "json", "verbose_json"
        language="en",  # Optional: ISO-639-1 code
        temperature=0.0  # Recommended for transcription
    )

print(transcription)  # Returns text directly if response_format="text"
```

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `file` | file object | Yes* | - | Audio file to transcribe |
| `url` | string | Yes* | - | Audio URL (alternative to file) |
| `model` | string | Yes | - | Model ID: `whisper-large-v3-turbo` or `whisper-large-v3` |
| `response_format` | string | No | `json` | Format: `json`, `text`, or `verbose_json` |
| `language` | string | No | Auto-detect | ISO-639-1 language code (e.g., "en", "es") |
| `prompt` | string | No | - | Context/spelling guide (max 224 tokens) |
| `temperature` | float | No | 0 | Temperature 0-1 (use 0 for transcription) |
| `timestamp_granularities[]` | array | No | `segment` | `word` and/or `segment` (requires `verbose_json`) |

*Either `file` or `url` is required

### Supported Audio Formats
- **Formats**: flac, mp3, mp4, mpeg, mpga, m4a, ogg, wav, webm
- **Max file size**: 25 MB (free tier), 100 MB (dev tier)
- **Recommended**: WAV or FLAC (WAV for lowest latency)
- **Auto-processing**: All audio downsampled to 16KHz mono

### Response Formats

#### `text` (simplest)
```python
response_format="text"
# Returns: "This is the transcribed text."
```

#### `json` (default)
```python
response_format="json"
# Returns: {"text": "This is the transcribed text."}
```

#### `verbose_json` (with timestamps)
```python
response_format="verbose_json"
timestamp_granularities=["word", "segment"]
# Returns detailed metadata including timestamps, confidence scores
```

### Verbose JSON Metadata

When using `verbose_json`, you get quality indicators:

```json
{
  "text": "document that the functional specification",
  "segments": [{
    "id": 8,
    "start": 43.92,
    "end": 50.16,
    "text": "document that the functional specification",
    "avg_logprob": -0.097569615,
    "no_speech_prob": 0.012814695,
    "compression_ratio": 1.6637554
  }]
}
```

**Metadata meanings:**
- `avg_logprob`: Confidence (-0.1 = high confidence, -0.5+ = issues)
- `no_speech_prob`: Silence probability (0.01 = definitely speech, 0.9+ = silence)
- `compression_ratio`: Speech pattern quality (~1.5-2.0 = normal)

## SpeakEasy Usage

### Recommended Configuration
```python
from groq import Groq
import tempfile

class GroqWhisperASR:
    def __init__(self, api_key, model="whisper-large-v3-turbo"):
        self.client = Groq(api_key=api_key)
        self.model = model

    def transcribe(self, audio_bytes: bytes) -> str:
        # Save bytes to temp file (Groq requires file upload)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
            temp_audio.write(audio_bytes)
            temp_audio_path = temp_audio.name

        with open(temp_audio_path, "rb") as audio_file:
            transcription = self.client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                response_format="text",
                language="en",  # Improves accuracy and latency
                temperature=0.0
            )

        return transcription
```

## Rate Limits & Pricing

### Free Tier
- 100,000 tokens/day for Whisper models
- 25 MB max file size

### Pricing (Dev Tier)
- Whisper Large V3 Turbo: **$0.04/hour** of audio
- Minimum billed length: 10 seconds

## Best Practices

1. **Optimize audio**: Convert to 16KHz mono WAV before uploading
   ```bash
   ffmpeg -i input.mp3 -ar 16000 -ac 1 output.wav
   ```

2. **Set language**: Always specify `language="en"` for English (improves accuracy & speed)

3. **Use temperature 0**: For transcription, `temperature=0.0` gives most accurate results

4. **Prompt for context**: Use `prompt` to specify domain-specific terms
   ```python
   prompt="speakeasy kubernetes docker"  # Help model spell technical terms
   ```

5. **Chunk large files**: Split audio >25MB into overlapping segments

## Error Handling
```python
from groq import APIError, RateLimitError

try:
    transcription = client.audio.transcriptions.create(...)
except RateLimitError:
    print("Rate limit exceeded, retry later")
except APIError as e:
    print(f"API error: {e}")
```

## Free Tier Limitations
- 100k tokens/day ≈ 25-50 hours of audio (Whisper tokenization varies)
- Resets daily at midnight UTC

---

**Documentation Source**: https://console.groq.com/docs/speech-to-text
