# pyperclip - Cross-Platform Clipboard

## Overview
Simple cross-platform clipboard access for copying and pasting text.

## Installation
```bash
pip install pyperclip
```

## Quick Start

```python
import pyperclip

# Copy text to clipboard
pyperclip.copy('Hello, World!')

# Get text from clipboard
text = pyperclip.paste()
print(text)  # 'Hello, World!'
```

## API Functions

### `pyperclip.copy(text)`

Copy text to clipboard.

**Parameters:**
- `text` (str): Text to copy to clipboard

**Returns:** None

**Example:**
```python
import pyperclip

pyperclip.copy('This text is now on the clipboard')
```

### `pyperclip.paste()`

Get text from clipboard.

**Parameters:** None

**Returns:** str - Current clipboard text

**Example:**
```python
import pyperclip

current_clipboard = pyperclip.paste()
print(f"Clipboard contains: {current_clipboard}")
```

## Platform Support

### macOS
Uses `pbcopy` and `pbpaste` commands (built-in).

No additional dependencies needed.

### Windows
Uses Windows API (built-in).

No additional dependencies needed.

### Linux
Requires one of the following:
- `xclip` (recommended): `sudo apt-get install xclip`
- `xsel`: `sudo apt-get install xsel`
- `wl-clipboard` (for Wayland): `sudo apt-get install wl-clipboard`
- Alternative: PyQt5 or PyQt6

**Install xclip:**
```bash
sudo apt-get install xclip
```

## SpeakEasy Implementation

### Text Injector Class

```python
import pyperclip
import time
from pynput.keyboard import Controller, Key

class TextInjector:
    def __init__(self):
        self.keyboard = Controller()

    def inject_text(self, text: str) -> bool:
        """
        Inject text into active application using clipboard.

        Args:
            text: Text to inject

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Save current clipboard content
            original_clipboard = pyperclip.paste()

            # Copy new text to clipboard
            pyperclip.copy(text)

            # Small delay to ensure clipboard is updated
            time.sleep(0.05)

            # Simulate Cmd+V (macOS) or Ctrl+V (Windows/Linux)
            self._paste_from_clipboard()

            # Small delay before restoring clipboard
            time.sleep(0.1)

            # Restore original clipboard content
            pyperclip.copy(original_clipboard)

            return True

        except Exception as e:
            print(f"Error injecting text: {e}")
            return False

    def _paste_from_clipboard(self):
        """Simulate paste command (platform-specific)."""
        import platform

        system = platform.system()

        if system == 'Darwin':  # macOS
            # Cmd+V
            with self.keyboard.pressed(Key.cmd):
                self.keyboard.press('v')
                self.keyboard.release('v')
        else:  # Windows/Linux
            # Ctrl+V
            with self.keyboard.pressed(Key.ctrl):
                self.keyboard.press('v')
                self.keyboard.release('v')
```

### Usage
```python
injector = TextInjector()

# Inject formatted text
success = injector.inject_text("This is the cleaned up transcription.")

if success:
    print("Text injected successfully!")
else:
    print("Failed to inject text")
```

### Simpler Version (No Clipboard Restore)

```python
import pyperclip
from pynput.keyboard import Controller, Key
import platform

def inject_text(text: str):
    """Simple text injection via clipboard."""
    # Copy to clipboard
    pyperclip.copy(text)

    # Simulate paste
    keyboard = Controller()

    if platform.system() == 'Darwin':  # macOS
        with keyboard.pressed(Key.cmd):
            keyboard.tap('v')
    else:  # Windows/Linux
        with keyboard.pressed(Key.ctrl):
            keyboard.tap('v')
```

## Common Patterns

### Check if Clipboard is Empty
```python
import pyperclip

def is_clipboard_empty():
    """Check if clipboard contains text."""
    content = pyperclip.paste()
    return not content or content.strip() == ''

if is_clipboard_empty():
    print("Clipboard is empty")
```

### Preserve Clipboard State
```python
import pyperclip

def with_preserved_clipboard(text_to_inject: str):
    """Inject text while preserving clipboard."""
    # Save original
    original = pyperclip.paste()

    try:
        # Use clipboard
        pyperclip.copy(text_to_inject)
        # ... do paste operation ...

    finally:
        # Always restore
        pyperclip.copy(original)
```

### Monitor Clipboard Changes
```python
import pyperclip
import time

def monitor_clipboard(interval=0.1):
    """Watch for clipboard changes."""
    recent_value = pyperclip.paste()

    while True:
        current_value = pyperclip.paste()

        if current_value != recent_value:
            print(f"Clipboard changed to: {current_value}")
            recent_value = current_value

        time.sleep(interval)
```

## Limitations

### Text Only
Pyperclip **only handles plaintext**. It cannot:
- Copy/paste images
- Copy/paste formatted text (HTML/RTF)
- Copy/paste files
- Handle binary data

### Platform-Specific Newlines
```python
# Newlines may differ by platform
text = "Line 1\nLine 2"
pyperclip.copy(text)

# On Windows: "Line 1\r\nLine 2"
# On Unix/Mac: "Line 1\nLine 2"
```

### Size Limitations
Most systems have clipboard size limits (typically several MB for text).

## Error Handling

### Common Errors

**Linux: "Pyperclip could not find a copy/paste mechanism"**
```python
try:
    pyperclip.copy('test')
except pyperclip.PyperclipException:
    print("Install xclip: sudo apt-get install xclip")
```

**Permission denied:**
```python
import pyperclip

try:
    pyperclip.copy('text')
    pyperclip.paste()
except PermissionError:
    print("Clipboard access denied")
```

### Robust Implementation
```python
import pyperclip
import time

def safe_copy(text: str, max_retries: int = 3) -> bool:
    """Copy with retry logic."""
    for attempt in range(max_retries):
        try:
            pyperclip.copy(text)
            # Verify it was copied
            time.sleep(0.05)
            if pyperclip.paste() == text:
                return True
        except Exception as e:
            print(f"Copy attempt {attempt + 1} failed: {e}")
            time.sleep(0.1)

    return False
```

## Best Practices

### 1. Always Preserve User's Clipboard
```python
# ✓ Good: restore original clipboard
original = pyperclip.paste()
pyperclip.copy(new_text)
# ... do paste ...
pyperclip.copy(original)

# ❌ Bad: user loses clipboard content
pyperclip.copy(new_text)
# ... do paste ...
# Original clipboard content is lost!
```

### 2. Add Small Delays
```python
pyperclip.copy(text)
time.sleep(0.05)  # Give clipboard time to update
# ... paste operation ...
```

### 3. Verify Critical Operations
```python
pyperclip.copy(important_text)
time.sleep(0.05)
if pyperclip.paste() == important_text:
    print("✓ Clipboard updated successfully")
```

### 4. Handle Exceptions
```python
try:
    pyperclip.copy(text)
except pyperclip.PyperclipException as e:
    print(f"Clipboard error: {e}")
    # Fallback to alternative method
```

## Alternative: Direct Platform APIs

For more control, use platform-specific APIs:

### macOS (via PyObjC)
```python
from AppKit import NSPasteboard, NSStringPboardType

pb = NSPasteboard.generalPasteboard()
pb.clearContents()
pb.setString_forType_('Hello, World!', NSStringPboardType)
```

### Windows (via win32clipboard)
```python
import win32clipboard

win32clipboard.OpenClipboard()
win32clipboard.EmptyClipboard()
win32clipboard.SetClipboardText('Hello, World!')
win32clipboard.CloseClipboard()
```

## Testing Clipboard Operations

```python
import pyperclip

def test_clipboard():
    """Test clipboard copy/paste."""
    test_text = "Test clipboard content"

    # Save original
    original = pyperclip.paste()

    try:
        # Test copy
        pyperclip.copy(test_text)

        # Test paste
        result = pyperclip.paste()

        assert result == test_text, f"Expected '{test_text}', got '{result}'"
        print("✓ Clipboard test passed")

    finally:
        # Restore original
        pyperclip.copy(original)

test_clipboard()
```

## Integration with pynput

Complete example combining pyperclip + pynput:

```python
import pyperclip
from pynput.keyboard import Controller, Key
import platform
import time

class ClipboardInjector:
    def __init__(self):
        self.keyboard = Controller()
        self.system = platform.system()

    def inject(self, text: str, preserve_clipboard: bool = True) -> bool:
        """Inject text using clipboard method."""
        original = pyperclip.paste() if preserve_clipboard else None

        try:
            # Copy text
            pyperclip.copy(text)
            time.sleep(0.05)

            # Paste it
            self._simulate_paste()
            time.sleep(0.1)

            # Restore clipboard
            if preserve_clipboard and original is not None:
                pyperclip.copy(original)

            return True

        except Exception as e:
            print(f"Injection failed: {e}")
            return False

    def _simulate_paste(self):
        """Platform-specific paste command."""
        if self.system == 'Darwin':  # macOS
            with self.keyboard.pressed(Key.cmd):
                self.keyboard.tap('v')
        else:  # Windows/Linux
            with self.keyboard.pressed(Key.ctrl):
                self.keyboard.tap('v')
```

## Performance Notes

- Clipboard operations are **very fast** (< 1ms typically)
- Add **50-100ms delays** for reliability
- Clipboard access is **thread-safe** on most platforms
- No significant memory overhead for typical text sizes

---

**Documentation Source**: https://github.com/asweigart/pyperclip
