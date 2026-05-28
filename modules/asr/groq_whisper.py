"""
Groq Whisper ASR implementation.

Uses Groq's hosted Whisper Large V3 Turbo model for fast, accurate transcription.
"""

import tempfile
import os
from groq import Groq
from .base import ASREngine


class GroqWhisperASR(ASREngine):
    """ASR engine using Groq's Whisper API."""

    def __init__(self, api_key: str, model: str = "whisper-large-v3-turbo"):
        """
        Initialize Groq Whisper ASR.

        Args:
            api_key: Groq API key
            model: Whisper model to use (default: whisper-large-v3-turbo)
        """
        self.client = Groq(api_key=api_key)
        self.model = model

    def transcribe(self, audio_bytes: bytes) -> str:
        """
        Convert audio bytes to text via Groq API.

        Groq requires file upload, so we save bytes to a temporary file first.

        Args:
            audio_bytes: Audio data in WAV format

        Returns:
            str: Transcribed text (raw, with filler words)

        Raises:
            RuntimeError: If transcription fails
        """
        temp_file_path = None

        try:
            # Save audio bytes to temporary WAV file
            # Groq API requires file upload
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_file.write(audio_bytes)
                temp_file_path = temp_file.name

            # Transcribe via Groq API
            with open(temp_file_path, "rb") as audio_file:
                transcription = self.client.audio.transcriptions.create(
                    model=self.model,
                    file=audio_file,
                    response_format="text",
                    language="en",  # English for best results
                    temperature=0.0  # Deterministic output
                )

            # Return raw transcription text
            return transcription.strip()

        except Exception as e:
            raise RuntimeError(f"Groq transcription failed: {e}")

        finally:
            # Clean up temporary file
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                except Exception:
                    pass  # Ignore cleanup errors
