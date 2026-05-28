"""
macOS active application detector using PyObjC.

Detects which application is currently active to provide context for LLM formatting.
"""

try:
    from AppKit import NSWorkspace
    PYOBJC_AVAILABLE = True
except ImportError:
    PYOBJC_AVAILABLE = False
    print("Warning: PyObjC not available. Context detection will not work.")
    print("Install with: pip install pyobjc-framework-Cocoa")


class ContextDetector:
    """Detects active macOS application for context-aware text formatting."""

    def __init__(self):
        """Initialize context detector with app-to-context mapping."""
        # Map app names to context types
        self.app_mapping = {
            # Professional apps
            "Slack": "professional",
            "Mail": "professional",
            "Outlook": "professional",
            "Gmail": "professional",
            "Thunderbird": "professional",
            "Notion": "professional",

            # Casual messaging apps
            "Messages": "casual",
            "WhatsApp": "casual",
            "iMessage": "casual",
            "Telegram": "casual",
            "Discord": "casual",

            # Technical/code apps
            "Code": "technical",
            "Visual Studio Code": "technical",
            "VSCode": "technical",
            "PyCharm": "technical",
            "IntelliJ IDEA": "technical",
            "Xcode": "technical",
            "Terminal": "technical",
            "iTerm": "technical",
            "iTerm2": "technical",

            # Note-taking (general)
            "Notes": "general",
            "TextEdit": "general",
            "Bear": "general",
            "Obsidian": "general",
        }

    def get_active_app(self) -> str:
        """
        Get name of active macOS application.

        Returns:
            str: Application name (e.g., "Slack", "Messages")

        Raises:
            RuntimeError: If PyObjC is not available
        """
        if not PYOBJC_AVAILABLE:
            raise RuntimeError(
                "PyObjC not available. Install with: pip install pyobjc-framework-Cocoa"
            )

        try:
            workspace = NSWorkspace.sharedWorkspace()
            active_app = workspace.activeApplication()
            app_name = active_app.get('NSApplicationName', 'Unknown')
            return app_name
        except Exception as e:
            print(f"Warning: Failed to get active app: {e}")
            return "Unknown"

    def get_app_context(self) -> dict:
        """
        Get context information about active app.

        Returns:
            dict: Context information with keys:
                - app_name: str (e.g., "Slack")
                - context_type: str (e.g., "professional", "casual", "technical", "general")
                - tone: str (e.g., "professional tone, complete sentences")

        Example:
            {
                "app_name": "Slack",
                "context_type": "professional",
                "tone": "professional tone, complete sentences"
            }
        """
        app_name = self.get_active_app()
        context_type = self.app_mapping.get(app_name, "general")

        # Define tone based on context type
        tone_mapping = {
            "professional": "professional tone, complete sentences",
            "casual": "casual tone, shorter phrases OK",
            "technical": "preserve technical syntax, variable names",
            "general": "neutral tone"
        }

        return {
            "app_name": app_name,
            "context_type": context_type,
            "tone": tone_mapping[context_type]
        }


# Fallback implementation if PyObjC not available
class MockContextDetector:
    """Mock context detector that always returns 'general' context."""

    def get_active_app(self) -> str:
        """Always returns 'Unknown'."""
        return "Unknown"

    def get_app_context(self) -> dict:
        """Always returns general context."""
        return {
            "app_name": "Unknown",
            "context_type": "general",
            "tone": "neutral tone"
        }
