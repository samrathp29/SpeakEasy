"""
Google Gemini text formatter.

Uses Gemini 2.5 Flash for fast, context-aware text cleanup and formatting.
"""

from google import genai
from .base import LLMProcessor


class GeminiFormatter(LLMProcessor):
    """LLM processor using Google Gemini API."""

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash"):
        """
        Initialize Gemini formatter.

        Args:
            api_key: Google Gemini API key
            model: Gemini model to use (default: gemini-2.5-flash)
        """
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def format_text(self, raw_text: str, context: dict, user_prefs: dict) -> str:
        """
        Clean up transcribed text using Gemini.

        Args:
            raw_text: Raw ASR transcription
            context: Context information (app_name, context_type, tone)
            user_prefs: User preferences (personal_dictionary, style_preferences)

        Returns:
            str: Cleaned and formatted text

        Raises:
            RuntimeError: If formatting fails
        """
        if not raw_text or not raw_text.strip():
            return ""

        try:
            # Build system instruction based on context and preferences
            system_instruction = self._build_system_instruction(context, user_prefs)

            # Call Gemini API
            response = self.client.models.generate_content(
                model=self.model,
                contents=f"Clean up this transcript:\n\n{raw_text}",
                config={
                    "system_instruction": system_instruction,
                    "temperature": 0.0  # Deterministic output
                }
            )

            # Extract text from response
            formatted_text = response.text.strip()

            return formatted_text

        except Exception as e:
            raise RuntimeError(f"Gemini formatting failed: {e}")

    def _build_system_instruction(self, context: dict, user_prefs: dict) -> str:
        """
        Build context-aware system instruction for Gemini.

        Args:
            context: Context information (app_name, context_type, tone)
            user_prefs: User preferences (personal_dictionary, style_preferences)

        Returns:
            str: System instruction prompt
        """
        # Base instruction
        instruction = """You are a text formatting assistant. Clean up speech transcriptions:
- Remove filler words (um, uh, like, you know, so yeah)
- Fix grammar and punctuation
- Make it natural and readable
- Do not add information not in the original
- Keep the meaning and intent intact"""

        # Add context-specific tone
        app_name = context.get("app_name", "")
        context_type = context.get("context_type", "general")

        if context_type == "professional" or app_name in ["Slack", "Mail", "Outlook", "Gmail"]:
            instruction += "\n- Use professional tone with complete sentences"
            instruction += "\n- Ensure proper capitalization and formal punctuation"
        elif context_type == "casual" or app_name in ["Messages", "WhatsApp", "iMessage"]:
            instruction += "\n- Use casual tone, shorter phrases are OK"
            instruction += "\n- Can be more conversational and relaxed"
        elif context_type == "technical" or app_name in ["Code", "VSCode", "Visual Studio Code", "Terminal", "iTerm", "PyCharm"]:
            instruction += "\n- Preserve technical syntax and variable names"
            instruction += "\n- Keep code-related terms exact"
            instruction += "\n- Maintain technical accuracy"

        # Add personal dictionary
        personal_dict = user_prefs.get("personal_dictionary", [])
        if personal_dict:
            instruction += f"\n- Always spell these correctly: {', '.join(personal_dict)}"

        # Add style preferences
        style = user_prefs.get("style_preferences", {})

        if style.get("prefer_dashes"):
            instruction += "\n- Use dashes instead of parentheses for asides"

        if not style.get("emoji", False):
            instruction += "\n- Do not add emojis"

        if style.get("capitalization") == "lowercase":
            instruction += "\n- Use lowercase style"
        elif style.get("capitalization") == "sentence":
            instruction += "\n- Use sentence case"

        return instruction
