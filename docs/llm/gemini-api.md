# Google Gemini API - Text Generation

## Overview
Google Gemini 2.5 Flash is a fast, affordable LLM perfect for text cleanup and formatting tasks.

## Installation
```bash
pip install -U google-genai
```

## Authentication

### Set API Key as Environment Variable (Recommended)
```bash
export GEMINI_API_KEY="your-api-key"
```

The client will automatically pick it up:
```python
from google import genai

client = genai.Client()  # Reads GEMINI_API_KEY automatically
```

### Or Pass API Key Explicitly
```python
from google import genai

client = genai.Client(api_key="your-api-key")
```

## Get Your API Key
Create a free API key at: https://aistudio.google.com/app/apikey

## Available Models

| Model | Best For | Speed | Cost |
|-------|----------|-------|------|
| `gemini-2.5-flash` | Text cleanup, formatting | Fast | Low |
| `gemini-2.0-flash-exp` | Experimental, free | Very fast | Free (experimental) |

**For SpeakEasy**: Use `gemini-2.5-flash`

## Text Generation API

### Basic Usage
```python
from google import genai

client = genai.Client()

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Explain how AI works in a few words"
)

print(response.text)
```

### With System Instructions (Recommended for SpeakEasy)
```python
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="um so yeah I think uh we should like meet tomorrow",
    config={
        "system_instruction": """You are a text cleanup assistant.
        Remove filler words (um, uh, like, so, yeah).
        Fix grammar and punctuation.
        Keep the meaning intact.
        Return ONLY the cleaned text, no explanations.""",
        "temperature": 0.0,
        "max_output_tokens": 500
    }
)

print(response.text)  # Output: "We should meet tomorrow."
```

## Parameters

### `generate_content()` Method

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model` | string | Yes | - | Model name: `"gemini-2.5-flash"` |
| `contents` | string/list | Yes | - | The prompt/input text |
| `config` | dict | No | - | Configuration options (see below) |

### Configuration Options (`config` parameter)

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `system_instruction` | string | None | System prompt that sets behavior |
| `temperature` | float | 1.0 | Randomness (0.0 = deterministic, 1.0 = creative) |
| `max_output_tokens` | int | 8192 | Maximum tokens in response |
| `top_p` | float | 0.95 | Nucleus sampling threshold |
| `top_k` | int | 40 | Top-k sampling parameter |
| `candidate_count` | int | 1 | Number of response variations |

## SpeakEasy Implementation

### Text Cleanup Class
```python
from google import genai

class GeminiFormatter:
    def __init__(self, api_key=None):
        self.client = genai.Client(api_key=api_key) if api_key else genai.Client()
        self.model = "gemini-2.5-flash"

    def format_text(self, raw_text: str, context: str = None, user_prefs: dict = None) -> str:
        """Clean up and format transcribed text."""

        # Build system instruction based on context and preferences
        system_prompt = self._build_system_prompt(context, user_prefs)

        response = self.client.models.generate_content(
            model=self.model,
            contents=raw_text,
            config={
                "system_instruction": system_prompt,
                "temperature": 0.0,  # Deterministic for consistency
                "max_output_tokens": 500
            }
        )

        return response.text.strip()

    def _build_system_prompt(self, context: str = None, user_prefs: dict = None) -> str:
        """Build context-aware system prompt."""

        base_prompt = """You are a text cleanup assistant for voice dictation.

Tasks:
1. Remove filler words: um, uh, like, so, yeah, you know
2. Fix grammar and punctuation
3. Preserve the original meaning exactly
4. Return ONLY the cleaned text, no explanations or meta-commentary
"""

        # Add context-specific instructions
        if context == "Slack" or context == "Email":
            base_prompt += "\n5. Use professional tone\n6. Capitalize properly"
        elif context == "Messages":
            base_prompt += "\n5. Keep casual tone\n6. Use lowercase for informal style"
        elif context == "Code":
            base_prompt += "\n5. Preserve technical terms and syntax\n6. Don't alter code-like text"

        # Add user preferences
        if user_prefs:
            if user_prefs.get("prefer_dashes"):
                base_prompt += "\n7. Use em dashes (—) for parenthetical statements"
            if not user_prefs.get("emoji", True):
                base_prompt += "\n8. Never add emojis"

        return base_prompt
```

### Usage Example
```python
formatter = GeminiFormatter()

raw_text = "um so yeah I think uh we should like meet tomorrow at 3pm you know"
cleaned = formatter.format_text(raw_text, context="Slack")

print(cleaned)
# Output: "I think we should meet tomorrow at 3pm."
```

## Response Object

### Accessing Response Text
```python
response = client.models.generate_content(...)

# Get the text
text = response.text

# Or access full structure
print(response.candidates[0].content.parts[0].text)
```

### Error Handling
```python
from google.genai import errors

try:
    response = client.models.generate_content(...)
except errors.APIError as e:
    print(f"API error: {e}")
except errors.QuotaExceededError:
    print("Rate limit exceeded")
```

## Rate Limits & Pricing

### Free Tier (As of 2026)
- **15 RPM** (requests per minute)
- **1 million TPM** (tokens per minute)
- **1,500 RPD** (requests per day)

### Gemini 2.5 Flash Pricing
- **Input**: $0.075 per 1M tokens
- **Output**: $0.30 per 1M tokens
- **Context caching**: $0.01875 per 1M tokens (75% discount)

### Typical SpeakEasy Usage
- Average dictation: ~50-200 tokens (input + output)
- Cost per dictation: **$0.00001 - $0.00004** (~$0.01-0.04 per 1000 dictations)
- Free tier covers ~1,500 dictations/day

## Best Practices for SpeakEasy

### 1. Use Low Temperature
```python
config={"temperature": 0.0}  # Consistent, predictable output
```

### 2. Set Clear System Instructions
```python
system_instruction="Remove filler words. Fix grammar. Return ONLY cleaned text."
```

### 3. Limit Output Tokens
```python
config={"max_output_tokens": 500}  # Prevent runaway generation
```

### 4. Add Personal Dictionary to Prompt
```python
personal_dict = ["speakeasy", "kubernetes", "pytest"]
system_instruction += f"\n\nAlways spell these correctly: {', '.join(personal_dict)}"
```

### 5. Handle Empty/Short Responses
```python
response = client.models.generate_content(...)
if not response.text or len(response.text.strip()) < 3:
    return raw_text  # Fallback to original if cleanup fails
```

## Streaming (Optional)

For real-time feedback:
```python
response_stream = client.models.generate_content_stream(
    model="gemini-2.5-flash",
    contents="Clean this text: um hello world"
)

for chunk in response_stream:
    print(chunk.text, end="")
```

## Prompt Engineering Tips

### For Speech Cleanup
```python
system_instruction = """You are a speech-to-text cleanup assistant.

Rules:
- Remove: um, uh, like, so, yeah, you know, I mean
- Fix grammar and punctuation
- DO NOT change the meaning
- DO NOT add information
- DO NOT rephrase; only clean
- Return the cleaned text directly
"""
```

### For Context-Aware Formatting
```python
# Email/Slack
"Use professional tone. Capitalize sentences. Add proper punctuation."

# Messaging
"Keep casual tone. Use standard grammar but informal style."

# Code comments
"Preserve technical terms. Format as clear comment text."

# Notes
"Structure as bullet points if listing multiple items."
```

## Common Pitfalls

### ❌ Don't Do This
```python
# Too vague - will add unwanted content
system_instruction = "Make this sound better"

# Too creative - inconsistent results
config = {"temperature": 1.0}
```

### ✅ Do This
```python
# Specific and constrained
system_instruction = "Remove filler words. Fix grammar. Return ONLY cleaned text."

# Deterministic
config = {"temperature": 0.0, "max_output_tokens": 500}
```

## Testing Your Prompts

Quick test script:
```python
test_cases = [
    "um so yeah I think we should like meet tomorrow",
    "uh let me check uh the calendar you know",
    "I mean basically just uh fix the bug"
]

for test in test_cases:
    result = formatter.format_text(test)
    print(f"Input:  {test}")
    print(f"Output: {result}\n")
```

---

**Documentation Source**: https://ai.google.dev/gemini-api/docs
