"""
Hotkey detection module using pynput.

Listens for global hotkey (default: Cmd+Shift+Space) and triggers callbacks
for press and release events.
"""

from pynput import keyboard
from typing import Callable, Optional
import threading


class HotkeyManager:
    """Manages global hotkey detection for dictation trigger."""

    def __init__(self, config: dict):
        """
        Initialize hotkey manager.

        Args:
            config: Configuration dict containing 'hotkey' key
        """
        self.hotkey = config.get("hotkey", "cmd+shift+space")
        self.press_callback: Optional[Callable] = None
        self.release_callback: Optional[Callable] = None
        self.listener: Optional[keyboard.Listener] = None
        self.hotkey_detector: Optional[keyboard.HotKey] = None
        self._is_pressed = False
        self._lock = threading.RLock()
        
        # Parse hotkey keys for precise release detection
        try:
            formatted = self._parse_hotkey(self.hotkey)
            parsed = keyboard.HotKey.parse(formatted)
            self.hotkey_keys = set(parsed)
            print(f"HotkeyManager: tracking keys {self.hotkey_keys}")
        except Exception as e:
            print(f"Error parsing hotkey: {e}")
            self.hotkey_keys = set()

    def _parse_hotkey(self, hotkey_str: str) -> str:
        """
        Parse hotkey string into pynput format.

        Args:
            hotkey_str: Hotkey string (e.g., "cmd+shift+space")

        Returns:
            str: pynput-formatted hotkey (e.g., "<cmd>+<shift>+<space>")
        """
        # Map common names to pynput format
        key_map = {
            "cmd": "cmd",
            "ctrl": "ctrl",
            "alt": "alt",
            "shift": "shift",
            "space": "space",
            "enter": "enter",
            "tab": "tab"
        }

        parts = hotkey_str.lower().split("+")
        pynput_parts = []

        for part in parts:
            part = part.strip()
            if part in key_map:
                pynput_parts.append(f"<{key_map[part]}>")
            else:
                # Single character key
                pynput_parts.append(part)

        return "+".join(pynput_parts)

    def on_press(self, callback: Callable) -> None:
        """
        Register callback for hotkey press event.

        Args:
            callback: Function to call when hotkey is pressed
        """
        self.press_callback = callback

    def on_release(self, callback: Callable) -> None:
        """
        Register callback for hotkey release event.

        Args:
            callback: Function to call when hotkey is released
        """
        self.release_callback = callback

    def _on_activate(self) -> None:
        """Internal: Handle hotkey activation (press)."""
        with self._lock:
            if not self._is_pressed:
                self._is_pressed = True
                if self.press_callback:
                    try:
                        self.press_callback()
                    except Exception as e:
                        print(f"Error in press callback: {e}")

    def _on_deactivate(self) -> None:
        """Internal: Handle hotkey deactivation (release)."""
        with self._lock:
            if self._is_pressed:
                self._is_pressed = False
                if self.release_callback:
                    try:
                        self.release_callback()
                    except Exception as e:
                        print(f"Error in release callback: {e}")

    def listen(self) -> None:
        """
        Start listening for hotkey events.

        This is a blocking call that runs until KeyboardInterrupt.
        """
        hotkey_formatted = self._parse_hotkey(self.hotkey)
        
        # Use pynput's HotKey helper to handle the combination logic
        self.hotkey_detector = keyboard.HotKey(
            keyboard.HotKey.parse(hotkey_formatted),
            self._on_activate
        )

        # Use keyboard listener with callbacks for press/release
        with keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        ) as listener:
            self.listener = listener
            print(f"Listening for hotkey: {self.hotkey}")
            try:
                listener.join()
            except KeyboardInterrupt:
                print("\nStopping hotkey listener...")

    def _on_key_press(self, key) -> None:
        """Handle individual key press to detect hotkey combination."""
        if self.hotkey_detector and self.listener:
            self.hotkey_detector.press(self.listener.canonical(key))

    def _on_key_release(self, key) -> None:
        """Handle individual key release."""
        if self.hotkey_detector and self.listener:
            # Canonicalize key
            canonical_key = self.listener.canonical(key)
            
            # Check if we were active before releasing
            with self._lock:
                was_active = self._is_pressed
            
            # Update hotkey detector
            self.hotkey_detector.release(canonical_key)
            
            # Trigger deactivation only if:
            # 1. We were active (recording)
            # 2. The key released is part of our hotkey combination
            if was_active:
                if canonical_key in self.hotkey_keys:
                    print(f"HotkeyManager: key {canonical_key} released, deactivating")
                    self._on_deactivate()
                # If we use modifiers, we might need special handling as they 
                # can be released as Key.shift vs Key.shift_l
                elif hasattr(canonical_key, 'name') and any(
                    hasattr(hk, 'name') and hk.name in (canonical_key.name if canonical_key.name else "")
                    for hk in self.hotkey_keys
                ):
                    print(f"HotkeyManager: modifier {canonical_key} released, deactivating")
                    self._on_deactivate()

    def stop(self) -> None:
        """Stop the hotkey listener."""
        if self.listener:
            self.listener.stop()


# Alternative implementation using GlobalHotKeys (simpler, recommended)
class HotkeyManagerSimple:
    """
    Simplified hotkey manager using pynput's GlobalHotKeys.

    Note: This only detects press, not release. For press/release detection,
    a custom keyboard listener is needed.
    """

    def __init__(self, config: dict):
        """
        Initialize hotkey manager.

        Args:
            config: Configuration dict containing 'hotkey' key
        """
        self.hotkey = config.get("hotkey", "cmd+shift+space")
        self.activate_callback: Optional[Callable] = None
        self.listener: Optional[keyboard.GlobalHotKeys] = None

    def on_activate(self, callback: Callable) -> None:
        """
        Register callback for hotkey activation.

        Args:
            callback: Function to call when hotkey is activated
        """
        self.activate_callback = callback

    def listen(self) -> None:
        """
        Start listening for hotkey.

        This is a blocking call.
        """
        hotkey_formatted = self._parse_hotkey(self.hotkey)

        def on_activate():
            if self.activate_callback:
                try:
                    self.activate_callback()
                except Exception as e:
                    print(f"Error in hotkey callback: {e}")

        with keyboard.GlobalHotKeys({
            hotkey_formatted: on_activate
        }) as listener:
            self.listener = listener
            print(f"Listening for hotkey: {self.hotkey}")
            try:
                listener.join()
            except KeyboardInterrupt:
                print("\nStopping hotkey listener...")

    def _parse_hotkey(self, hotkey_str: str) -> str:
        """Parse hotkey string into pynput format."""
        key_map = {
            "cmd": "cmd",
            "ctrl": "ctrl",
            "alt": "alt",
            "shift": "shift",
            "space": "space",
        }

        parts = hotkey_str.lower().split("+")
        pynput_parts = []

        for part in parts:
            part = part.strip()
            if part in key_map:
                pynput_parts.append(f"<{key_map[part]}>")
            else:
                pynput_parts.append(part)

        return "+".join(pynput_parts)

    def stop(self) -> None:
        """Stop the hotkey listener."""
        if self.listener:
            self.listener.stop()
