"""
Text injection module using clipboard + keyboard simulation.

Copies text to clipboard and simulates Cmd+V to paste into active app.
"""

import pyperclip
from pynput.keyboard import Controller, Key
import time


class TextInjector:
    """Injects text into active application via clipboard paste."""

    def __init__(self):
        """Initialize text injector."""
        self.keyboard = Controller()

    def inject_text(self, text: str) -> bool:
        """
        Insert text into active application.

        Steps:
        1. Copy text to clipboard
        2. Simulate Cmd+V to paste
        3. Small delay for paste to complete

        Args:
            text: Text to inject

        Returns:
            bool: True if successful, False otherwise
        """
        if not text:
            return False

        try:
            # Copy text to clipboard
            pyperclip.copy(text)

            # Small delay to ensure clipboard is updated
            time.sleep(0.1)

            # Simulate Cmd+V (macOS paste shortcut)
            self.keyboard.press(Key.cmd)
            self.keyboard.press('v')
            self.keyboard.release('v')
            self.keyboard.release(Key.cmd)

            # Small delay for paste to complete
            time.sleep(0.05)

            return True

        except Exception as e:
            print(f"Text injection failed: {e}")
            return False

    def inject_text_with_cleanup(self, text: str, clear_clipboard: bool = False) -> bool:
        """
        Insert text and optionally clear clipboard for privacy.

        Args:
            text: Text to inject
            clear_clipboard: If True, clear clipboard after paste

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Save original clipboard content
            original_clipboard = None
            if clear_clipboard:
                try:
                    original_clipboard = pyperclip.paste()
                except Exception:
                    pass

            # Inject text
            success = self.inject_text(text)

            # Clear or restore clipboard
            if success and clear_clipboard:
                time.sleep(0.1)  # Wait for paste to complete
                if original_clipboard is not None:
                    pyperclip.copy(original_clipboard)
                else:
                    pyperclip.copy("")  # Clear clipboard

            return success

        except Exception as e:
            print(f"Text injection with cleanup failed: {e}")
            return False
