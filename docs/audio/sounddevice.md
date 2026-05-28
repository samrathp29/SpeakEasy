# sounddevice - Audio Recording

## Overview
Python bindings for PortAudio library to record and play audio using NumPy arrays.

## Installation
```bash
pip install sounddevice
```

## Quick Start

### Record Audio to NumPy Array
```python
import sounddevice as sd
import numpy as np

# Record 3 seconds of audio
duration = 3  # seconds
samplerate = 16000  # 16kHz (optimal for speech)
channels = 1  # mono

audio = sd.rec(
    int(duration * samplerate),
    samplerate=samplerate,
    channels=channels,
    dtype='int16'
)

sd.wait()  # Wait for recording to finish

print(audio.shape)  # (48000, 1) for 3 seconds at 16kHz
```

## Core Functions

### `sd.rec()` - Record Audio

**Signature:**
```python
sd.rec(
    frames,
    samplerate=None,
    channels=None,
    dtype='float32',
    device=None,
    blocking=False
)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `frames` | int | Required | Number of frames to record |
| `samplerate` | int | 44100 | Sample rate in Hz (use 16000 for speech) |
| `channels` | int | 1 | Number of channels (1=mono, 2=stereo) |
| `dtype` | string | 'float32' | Data type: 'int16', 'int32', 'float32' |
| `device` | int/str | None | Input device ID or name (None = default) |
| `blocking` | bool | False | If True, wait for recording to complete |

**Returns:** NumPy array of shape `(frames, channels)`

**Example:**
```python
# Record 5 seconds at 16kHz, mono, int16
audio = sd.rec(
    frames=5 * 16000,
    samplerate=16000,
    channels=1,
    dtype='int16',
    blocking=True  # Wait until done
)
```

### `sd.wait()` - Wait for Recording

Block until current recording/playback finishes:
```python
sd.rec(...)
sd.wait()  # Blocks until recording complete
```

### `sd.stop()` - Stop Current Operation

Stop ongoing recording or playback:
```python
sd.rec(...)
sd.stop()  # Stop immediately
```

## InputStream - Continuous Recording

For continuous/callback-based recording:

```python
import sounddevice as sd
import queue

audio_queue = queue.Queue()

def audio_callback(indata, frames, time, status):
    """Called for each audio block."""
    if status:
        print(f"Audio callback status: {status}")
    audio_queue.put(indata.copy())

# Create input stream
stream = sd.InputStream(
    samplerate=16000,
    channels=1,
    dtype='int16',
    blocksize=1024,  # Frames per buffer
    callback=audio_callback
)

# Start recording
stream.start()

# ... do something ...

# Stop recording
stream.stop()
stream.close()
```

### InputStream Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `samplerate` | int | 44100 | Sample rate in Hz |
| `channels` | int | 1 | Number of input channels |
| `dtype` | string | 'float32' | Data type of audio data |
| `blocksize` | int | 0 | Frames per buffer (0=auto) |
| `device` | int/str | None | Input device (None=default) |
| `callback` | function | None | Called for each audio block |

### Callback Signature
```python
def callback(indata, frames, time, status):
    """
    Args:
        indata (ndarray): Input audio data (frames, channels)
        frames (int): Number of frames
        time (CData): Time information
        status (CallbackFlags): Status flags (errors/warnings)
    """
    pass
```

## SpeakEasy Implementation

### Simple Recording Class
```python
import sounddevice as sd
import numpy as np
from typing import Optional

class AudioCapture:
    def __init__(self, samplerate=16000, channels=1, dtype='int16'):
        self.samplerate = samplerate
        self.channels = channels
        self.dtype = dtype
        self.recording = None

    def start_recording(self):
        """Start recording audio."""
        # Allocate buffer (max 30 seconds)
        max_duration = 30
        self.recording = sd.rec(
            frames=max_duration * self.samplerate,
            samplerate=self.samplerate,
            channels=self.channels,
            dtype=self.dtype
        )

    def stop_recording(self) -> np.ndarray:
        """Stop recording and return audio data."""
        sd.stop()  # Stop recording
        sd.wait()  # Ensure it's finished

        # Trim silence at end (approximate)
        audio = self.recording
        # Remove trailing zeros
        audio = audio[~np.all(audio == 0, axis=1)]

        return audio

    def get_audio_bytes(self, audio: np.ndarray) -> bytes:
        """Convert NumPy array to bytes."""
        return audio.tobytes()
```

### Usage
```python
capture = AudioCapture()

# Start recording
capture.start_recording()

# ... user is speaking ...

# Stop and get audio
audio_data = capture.stop_recording()
audio_bytes = capture.get_audio_bytes(audio_data)

print(f"Recorded {len(audio_data)} frames ({len(audio_data)/16000:.2f} seconds)")
```

### With Context Manager (Streaming)
```python
import sounddevice as sd
import queue
import numpy as np

class AudioStreamer:
    def __init__(self, samplerate=16000):
        self.samplerate = samplerate
        self.audio_queue = queue.Queue()
        self.stream = None

    def callback(self, indata, frames, time, status):
        if status:
            print(f"Status: {status}")
        self.audio_queue.put(indata.copy())

    def start(self):
        self.stream = sd.InputStream(
            samplerate=self.samplerate,
            channels=1,
            dtype='int16',
            callback=self.callback
        )
        self.stream.start()

    def stop(self) -> np.ndarray:
        self.stream.stop()
        self.stream.close()

        # Collect all audio chunks
        chunks = []
        while not self.audio_queue.empty():
            chunks.append(self.audio_queue.get())

        return np.concatenate(chunks) if chunks else np.array([])
```

## Device Selection

### List Available Devices
```python
import sounddevice as sd

# Print all devices
print(sd.query_devices())

# Get default input device
default_input = sd.query_devices(kind='input')
print(f"Default input: {default_input['name']}")
```

### Use Specific Device
```python
# By index
sd.rec(..., device=1)

# By name (partial match)
sd.rec(..., device='USB')
```

### Set Default Device
```python
sd.default.device = 'USB Microphone'
sd.default.samplerate = 16000
sd.default.channels = 1
```

## Audio Data Types

| dtype | Range | Best For |
|-------|-------|----------|
| `'int16'` | -32768 to 32767 | Speech (compact, compatible with Whisper) |
| `'int32'` | -2147483648 to 2147483647 | High precision |
| `'float32'` | -1.0 to 1.0 | Processing, effects |

**For SpeakEasy**: Use `'int16'` (compatible with WAV files and most ASR models)

## Best Practices

### 1. Use 16kHz for Speech Recognition
```python
samplerate=16000  # Optimal for Whisper and most speech models
```

### 2. Mono for Speech
```python
channels=1  # Speech doesn't need stereo
```

### 3. Check for Errors
```python
def callback(indata, frames, time, status):
    if status:
        print(f"Audio error: {status}")
```

### 4. Handle Overflows
```python
# If you get "Input overflow" warnings:
# - Increase blocksize
# - Simplify callback processing
stream = sd.InputStream(blocksize=2048)  # Larger buffer
```

### 5. Clean Up Resources
```python
try:
    stream.start()
    # ... recording ...
finally:
    stream.stop()
    stream.close()
```

## Converting to WAV Format

Use with `scipy.io.wavfile` to save:

```python
import sounddevice as sd
from scipy.io import wavfile

# Record
audio = sd.rec(5 * 16000, samplerate=16000, channels=1, dtype='int16', blocking=True)

# Save as WAV
wavfile.write('output.wav', 16000, audio)
```

## Common Issues

### "No Default Input Device"
```python
# List devices to find available ones
print(sd.query_devices())

# Explicitly set device
sd.default.device = 0  # Use first device
```

### "Input Overflow"
```python
# Increase blocksize to handle slower processing
stream = sd.InputStream(blocksize=4096)
```

### "PortAudio Error"
```bash
# On macOS, grant microphone permissions:
# System Preferences → Security & Privacy → Microphone
```

## Performance Tips

1. **Use appropriate blocksize**: Larger = less CPU, more latency
   ```python
   blocksize=1024  # Good balance for real-time
   blocksize=4096  # Better for batch processing
   ```

2. **Minimize callback work**: Process audio in separate thread
   ```python
   def callback(indata, frames, time, status):
       audio_queue.put(indata.copy())  # Just queue it, process later
   ```

3. **Pre-allocate buffers**: Avoid memory allocation in callbacks

4. **Close streams**: Release resources when done
   ```python
   stream.close()
   ```

---

**Documentation Source**: https://python-sounddevice.readthedocs.io/
