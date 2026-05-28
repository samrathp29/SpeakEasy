"""
Base interface for ASR engines.

Allows swapping between different ASR providers (Groq, HuggingFace, local models).
"""

from abc import ABC, abstractmethod


class ASREngine(ABC):
    """Abstract base class for ASR engines."""

    @abstractmethod
    def transcribe(self, audio_bytes: bytes) -> str:
        """
        Convert audio bytes to text.

        Args:
            audio_bytes: Audio data in WAV format

        Returns:
            str: Transcribed text

        Raises:
            Exception: If transcription fails
        """
        pass
