# scipy.io.wavfile - WAV File I/O

## Overview
Read and write WAV files using NumPy arrays.

## Installation
```bash
pip install scipy
```

## Import
```python
from scipy.io import wavfile
```

## Writing WAV Files

### `wavfile.write()` Function

**Signature:**
```python
wavfile.write(filename, rate, data)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `filename` | string or file | Output WAV file path or file handle |
| `rate` | int | Sample rate in Hz (e.g., 16000, 44100) |
| `data` | ndarray | Audio data (1-D or 2-D NumPy array) |

**Example:**
```python
from scipy.io import wavfile
import numpy as np

# Create audio data
samplerate = 16000
duration = 3  # seconds
t = np.linspace(0, duration, samplerate * duration)
audio = np.sin(2 * np.pi * 440 * t)  # 440 Hz sine wave

# Write to file
wavfile.write('output.wav', samplerate, audio.astype(np.float32))
```

## Audio Data Types

### Supported NumPy dtypes

| NumPy dtype | WAV format | Min | Max | Best For |
|-------------|------------|-----|-----|----------|
| `uint8` | 8-bit PCM | 0 | 255 | Low quality |
| `int16` | 16-bit PCM | -32768 | 32767 | **Speech (recommended)** |
| `int32` | 32-bit PCM | -2147483648 | 2147483647 | High precision |
| `float32` | 32-bit float | -1.0 | +1.0 | Processing/effects |

**For SpeakEasy**: Use `int16` (most compatible with ASR models)

### Important Notes

- **8-bit PCM is unsigned** (0-255), all others are signed
- **Float format** expects values between -1.0 and +1.0
- **Automatic detection**: dtype determines WAV encoding

## Channel Layout

### Mono (1-D array)
```python
# Shape: (n_samples,)
audio = np.array([100, 200, 150, ...], dtype=np.int16)
wavfile.write('mono.wav', 16000, audio)
```

### Stereo (2-D array)
```python
# Shape: (n_samples, 2)
# Column 0 = left channel, Column 1 = right channel
left = np.array([100, 200, 150, ...])
right = np.array([110, 210, 160, ...])
stereo = np.column_stack((left, right))

wavfile.write('stereo.wav', 16000, stereo)
```

## Reading WAV Files

### `wavfile.read()` Function

**Signature:**
```python
rate, data = wavfile.read(filename)
```

**Returns:**
- `rate` (int): Sample rate
- `data` (ndarray): Audio data

**Example:**
```python
from scipy.io import wavfile

# Read WAV file
samplerate, audio = wavfile.read('input.wav')

print(f"Sample rate: {samplerate} Hz")
print(f"Audio shape: {audio.shape}")
print(f"Data type: {audio.dtype}")
print(f"Duration: {len(audio) / samplerate:.2f} seconds")
```

## SpeakEasy Usage

### Saving Recorded Audio
```python
import numpy as np
from scipy.io import wavfile

def save_audio(audio_data: np.ndarray, filename: str, samplerate: int = 16000):
    """Save NumPy audio array as WAV file."""
    # Ensure correct dtype
    if audio_data.dtype != np.int16:
        audio_data = audio_data.astype(np.int16)

    # Write WAV file
    wavfile.write(filename, samplerate, audio_data)
```

### Converting Bytes to WAV
```python
import numpy as np
from scipy.io import wavfile
import io

def bytes_to_wav_file(audio_bytes: bytes, filename: str, samplerate: int = 16000):
    """Convert raw audio bytes to WAV file."""
    # Convert bytes to NumPy array
    audio_array = np.frombuffer(audio_bytes, dtype=np.int16)

    # Write as WAV
    wavfile.write(filename, samplerate, audio_array)
```

### Creating Temporary WAV for API Upload
```python
import tempfile
from scipy.io import wavfile
import numpy as np

def create_temp_wav(audio_data: np.ndarray, samplerate: int = 16000) -> str:
    """Create temporary WAV file and return path."""
    # Create temp file
    temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
    temp_path = temp_file.name
    temp_file.close()

    # Write audio to temp file
    wavfile.write(temp_path, samplerate, audio_data)

    return temp_path
```

## Common Operations

### Convert Float32 to Int16
```python
import numpy as np

# Audio in float32 format (-1.0 to 1.0)
audio_float = np.array([0.5, -0.3, 0.8], dtype=np.float32)

# Convert to int16 for WAV
audio_int16 = (audio_float * 32767).astype(np.int16)

wavfile.write('output.wav', 16000, audio_int16)
```

### Convert Int16 to Float32
```python
import numpy as np

# Read int16 WAV
rate, audio_int16 = wavfile.read('input.wav')

# Convert to float32 (-1.0 to 1.0)
audio_float = audio_int16.astype(np.float32) / 32768.0

# Process audio...
```

### Normalize Audio
```python
import numpy as np

def normalize_audio(audio: np.ndarray) -> np.ndarray:
    """Normalize audio to use full int16 range."""
    max_val = np.abs(audio).max()
    if max_val > 0:
        normalized = (audio / max_val * 32767).astype(np.int16)
    else:
        normalized = audio.astype(np.int16)
    return normalized

# Usage
wavfile.write('normalized.wav', 16000, normalize_audio(audio))
```

### Trim Silence
```python
import numpy as np

def trim_silence(audio: np.ndarray, threshold: int = 500) -> np.ndarray:
    """Remove leading/trailing silence below threshold."""
    # Find non-silent samples
    non_silent = np.abs(audio) > threshold

    # Find first and last non-silent sample
    if non_silent.any():
        start = np.argmax(non_silent)
        end = len(non_silent) - np.argmax(non_silent[::-1])
        return audio[start:end]
    else:
        return audio

# Usage
trimmed = trim_silence(audio)
wavfile.write('trimmed.wav', 16000, trimmed)
```

## Best Practices

### 1. Always Specify Sample Rate
```python
wavfile.write('audio.wav', 16000, audio)  # ✓ Good
# Don't rely on defaults
```

### 2. Use Int16 for Speech
```python
audio = audio.astype(np.int16)  # Most compatible format
wavfile.write('speech.wav', 16000, audio)
```

### 3. Handle Multi-channel Data
```python
# For mono recordings
if len(audio.shape) == 2:
    audio = audio[:, 0]  # Use first channel only
```

### 4. Validate Audio Before Writing
```python
def validate_audio(audio: np.ndarray, samplerate: int):
    """Check audio data before writing."""
    assert audio.dtype == np.int16, "Audio must be int16"
    assert len(audio) > 0, "Audio cannot be empty"
    assert samplerate > 0, "Sample rate must be positive"
    assert len(audio.shape) in [1, 2], "Audio must be 1-D or 2-D"

validate_audio(audio, 16000)
wavfile.write('validated.wav', 16000, audio)
```

## Example: Complete Recording Pipeline

```python
import sounddevice as sd
import numpy as np
from scipy.io import wavfile

def record_and_save(duration: int, filename: str, samplerate: int = 16000):
    """Record audio and save as WAV file."""
    print(f"Recording for {duration} seconds...")

    # Record
    audio = sd.rec(
        int(duration * samplerate),
        samplerate=samplerate,
        channels=1,
        dtype='int16',
        blocking=True
    )

    print("Recording complete, saving...")

    # Save as WAV
    wavfile.write(filename, samplerate, audio)

    print(f"Saved to {filename}")
    return filename

# Usage
record_and_save(duration=5, filename='recording.wav')
```

## Common Errors

### ValueError: Unsupported dtype
```python
# ❌ Wrong: using float64
audio_float64 = np.array([0.5, 0.3], dtype=np.float64)
wavfile.write('out.wav', 16000, audio_float64)  # Error!

# ✓ Fix: use int16 or float32
audio_int16 = audio_float64.astype(np.int16)
wavfile.write('out.wav', 16000, audio_int16)  # Works!
```

### ValueError: Expected 1-D or 2-D array
```python
# ❌ Wrong: 3-D array
audio_3d = np.zeros((100, 2, 3))
wavfile.write('out.wav', 16000, audio_3d)  # Error!

# ✓ Fix: reshape to 2-D
audio_2d = audio_3d.reshape(-1, 2)
wavfile.write('out.wav', 16000, audio_2d)  # Works!
```

## Performance Tips

1. **Preallocate arrays**: Don't append to lists
   ```python
   # ✓ Good
   audio = np.zeros(duration * samplerate, dtype=np.int16)

   # ❌ Slow
   audio = []
   for sample in ...:
       audio.append(sample)
   ```

2. **Use memory mapping** for large files:
   ```python
   rate, audio = wavfile.read('large.wav', mmap=True)
   ```

3. **Batch processing**: Process in chunks for large files

---

**Documentation Source**: https://docs.scipy.org/doc/scipy/reference/generated/scipy.io.wavfile.write.html
