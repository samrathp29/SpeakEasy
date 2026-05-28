"""
Audio capture module using sounddevice.

Captures microphone audio and converts it to WAV format bytes.
Optimized for Groq Whisper API (16KHz mono).
"""

import sounddevice as sd
import numpy as np
from scipy.io import wavfile
import io
from typing import Optional


class AudioCapture:
    """Captures audio from microphone and returns WAV bytes."""

    def __init__(self, config: dict):
        """
        Initialize audio capture.

        Args:
            config: Configuration dict (currently unused, for future extension)
        """
        # Audio format optimized for Groq Whisper
        self.sample_rate = 16000  # 16KHz for optimal ASR performance
        self.channels = 1  # Mono
        self.dtype = 'int16'  # 16-bit PCM
        self.blocksize = 4096  # Prevent buffer overflow

        # Recording state
        self.audio_buffer = []
        self.stream: Optional[sd.InputStream] = None
        self.is_recording = False

    def _audio_callback(self, indata, frames, time, status):
        """
        Callback for sounddevice stream.

        Args:
            indata: Input audio data
            frames: Number of frames
            time: Time info
            status: Stream status
        """
        if status:
            print(f"Audio stream status: {status}")

        # Append audio data to buffer
        if self.is_recording:
            self.audio_buffer.append(indata.copy())

    def start(self) -> None:
        """
        Begin capturing audio from microphone.

        Opens audio stream and starts buffering.
        """
        # Clear previous buffer
        self.audio_buffer = []
        self.is_recording = True

        # Create and start audio stream
        try:
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=self.dtype,
                callback=self._audio_callback,
                blocksize=self.blocksize
            )
            self.stream.start()
        except Exception as e:
            self.is_recording = False
            raise RuntimeError(f"Failed to start audio capture: {e}")

    def stop(self) -> bytes:
        """
        Stop recording and return WAV audio bytes.

        Returns:
            bytes: Audio data in WAV format

        Raises:
            RuntimeError: If no audio was recorded or conversion failed
        """
        self.is_recording = False

        # Stop and close stream
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None

        # Check if we have audio data
        if not self.audio_buffer:
            raise RuntimeError("No audio data recorded")

        # Concatenate all audio chunks
        try:
            audio_data = np.concatenate(self.audio_buffer, axis=0)

            # Convert to WAV bytes
            wav_bytes = self._convert_to_wav(audio_data)

            return wav_bytes

        except Exception as e:
            raise RuntimeError(f"Failed to process audio: {e}")

    def _convert_to_wav(self, audio_data: np.ndarray) -> bytes:
        """
        Convert numpy audio array to WAV format bytes.

        Args:
            audio_data: Numpy array of audio samples

        Returns:
            bytes: WAV file as bytes
        """
        # Create in-memory bytes buffer
        wav_buffer = io.BytesIO()

        # Flatten to 1D if stereo
        if len(audio_data.shape) > 1:
            audio_data = audio_data.flatten()

        # Write WAV file to buffer
        wavfile.write(wav_buffer, self.sample_rate, audio_data)

        # Get bytes
        wav_bytes = wav_buffer.getvalue()
        wav_buffer.close()

        return wav_bytes

    def get_duration(self) -> float:
        """
        Get duration of recorded audio in seconds.

        Returns:
            float: Duration in seconds
        """
        if not self.audio_buffer:
            return 0.0

        total_frames = sum(chunk.shape[0] for chunk in self.audio_buffer)
        return total_frames / self.sample_rate
