"""
Base interface for LLM processors.

Allows swapping between different LLM providers (Gemini, OpenAI, local models).
"""

from abc import ABC, abstractmethod


class LLMProcessor(ABC):
    """Abstract base class for LLM text processors."""

    @abstractmethod
    def format_text(self, raw_text: str, context: dict, user_prefs: dict) -> str:
        """
        Clean and format transcribed text.

        Args:
            raw_text: Raw ASR transcription
            context: Context information (app name, context type, etc.)
            user_prefs: User preferences (personal dictionary, style, etc.)

        Returns:
            str: Cleaned and formatted text

        Raises:
            Exception: If formatting fails
        """
        pass
