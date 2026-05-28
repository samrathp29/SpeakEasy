"""
UI feedback module.

NOTE: Menu bar UI has been removed. All visual feedback is now handled by the flowbar module.
This module provides a no-op UIFeedback class for backwards compatibility.
"""


class UIFeedback:
    """No-op UI feedback class. Visual feedback is handled by flowbar module."""

    def __init__(self, app_name: str = "SpeakEasy"):
        """Initialize UI feedback (no-op)."""
        self.app = None

    def show_recording(self):
        """No-op: Visual feedback handled by flowbar."""
        pass

    def show_processing(self):
        """No-op: Visual feedback handled by flowbar."""
        pass

    def show_complete(self):
        """No-op: Visual feedback handled by flowbar."""
        pass

    def show_error(self, message: str):
        """Print error to console."""
        print(f"❌ Error: {message}")

    def show_idle(self):
        """No-op: Visual feedback handled by flowbar."""
        pass

    def run(self):
        """No-op: Main event loop is handled by PyQt6."""
        pass
