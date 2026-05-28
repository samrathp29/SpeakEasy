# macOS NSPasteboard (PyObjC)

## Overview
Native macOS clipboard API via PyObjC, providing more control than pyperclip.

## Installation
```bash
pip install pyobjc-framework-Cocoa
```

## Import
```python
from AppKit import NSPasteboard, NSStringPboardType
```

## Basic Usage

### Copy Text to Clipboard
```python
from AppKit import NSPasteboard, NSStringPboardType

# Get general pasteboard
pb = NSPasteboard.generalPasteboard()

# Clear existing content
pb.clearContents()

# Set string
text = "Hello, World!"
pb.setString_forType_(text, NSStringPboardType)
```

### Read Text from Clipboard
```python
from AppKit import NSPasteboard, NSStringPboardType

# Get general pasteboard
pb = NSPasteboard.generalPasteboard()

# Read string
text = pb.stringForType_(NSStringPboardType)
print(text)  # Current clipboard content
```

## Pasteboard Types

| Type | Constant | Description |
|------|----------|-------------|
| Plain text | `NSStringPboardType` | UTF-8 text |
| RTF | `NSRTFPboardType` | Rich text format |
| PDF | `NSPDFPboardType` | PDF data |
| TIFF | `NSTIFFPboardType` | Image data |
| File URLs | `NSFilenamesPboardType` | File paths |
| HTML | `NSHTMLPboardType` | HTML content |

**For SpeakEasy**: Use `NSStringPboardType` (plain text)

## NSPasteboard API

### `generalPasteboard()`
Get the system clipboard.

```python
pb = NSPasteboard.generalPasteboard()
```

### `clearContents()`
Clear all content from pasteboard.

```python
pb.clearContents()
```

### `setString_forType_(string, type)`
Set string content.

**Parameters:**
- `string` (str): Text to set
- `type` (str): Pasteboard type (use `NSStringPboardType`)

**Returns:** bool - True if successful

```python
success = pb.setString_forType_('Text content', NSStringPboardType)
```

### `stringForType_(type)`
Get string content.

**Parameters:**
- `type` (str): Pasteboard type

**Returns:** str or None

```python
text = pb.stringForType_(NSStringPboardType)
```

### `types()`
Get available data types on pasteboard.

```python
available_types = pb.types()
print(available_types)
```

## SpeakEasy Implementation

### NSPasteboard Text Injector

```python
from AppKit import NSPasteboard, NSStringPboardType
from pynput.keyboard import Controller, Key
import time

class MacOSTextInjector:
    """macOS-specific text injection using NSPasteboard."""

    def __init__(self):
        self.keyboard = Controller()
        self.pasteboard = NSPasteboard.generalPasteboard()

    def inject_text(self, text: str, preserve_clipboard: bool = True) -> bool:
        """
        Inject text into active application.

        Args:
            text: Text to inject
            preserve_clipboard: Whether to restore original clipboard

        Returns:
            bool: True if successful
        """
        try:
            # Save original clipboard
            original_text = None
            if preserve_clipboard:
                original_text = self.pasteboard.stringForType_(NSStringPboardType)

            # Set new text to clipboard
            self.pasteboard.clearContents()
            success = self.pasteboard.setString_forType_(text, NSStringPboardType)

            if not success:
                print("Failed to set clipboard content")
                return False

            # Small delay for clipboard update
            time.sleep(0.05)

            # Simulate Cmd+V
            with self.keyboard.pressed(Key.cmd):
                self.keyboard.tap('v')

            # Wait for paste to complete
            time.sleep(0.1)

            # Restore original clipboard
            if preserve_clipboard and original_text:
                self.pasteboard.clearContents()
                self.pasteboard.setString_forType_(original_text, NSStringPboardType)

            return True

        except Exception as e:
            print(f"Error injecting text: {e}")
            return False

    def get_clipboard_text(self) -> str:
        """Get current clipboard text."""
        return self.pasteboard.stringForType_(NSStringPboardType) or ""

    def set_clipboard_text(self, text: str) -> bool:
        """Set clipboard text."""
        self.pasteboard.clearContents()
        return self.pasteboard.setString_forType_(text, NSStringPboardType)
```

### Usage
```python
injector = MacOSTextInjector()

# Inject text
success = injector.inject_text("Formatted transcription text")

if success:
    print("✓ Text injected successfully")
```

## Advanced Features

### Multiple Data Types

Set multiple types simultaneously:

```python
from AppKit import NSPasteboard, NSStringPboardType, NSHTMLPboardType

pb = NSPasteboard.generalPasteboard()
pb.clearContents()

# Set both plain text and HTML
plain_text = "Hello, World!"
html = "<b>Hello, World!</b>"

pb.setString_forType_(plain_text, NSStringPboardType)
pb.setString_forType_(html, NSHTMLPboardType)
```

### Check Available Types

```python
pb = NSPasteboard.generalPasteboard()
types = pb.types()

if NSStringPboardType in types:
    print("Clipboard contains text")
```

### Custom Pasteboards

Create custom pasteboards for inter-app communication:

```python
from AppKit import NSPasteboard

# Create custom pasteboard
pb = NSPasteboard.pasteboardWithName_('MyCustomPasteboard')
pb.setString_forType_('Custom data', NSStringPboardType)
```

## Comparison: NSPasteboard vs pyperclip

| Feature | NSPasteboard | pyperclip |
|---------|--------------|-----------|
| Platform | macOS only | Cross-platform |
| Text types | Multiple formats | Plain text only |
| Control | Full native API | Simple copy/paste |
| Dependencies | pyobjc-framework-Cocoa | None (uses pbcopy/pbpaste) |
| Speed | Very fast | Fast |
| **Recommendation** | Use for macOS-specific features | Use for simplicity |

**For SpeakEasy**: `pyperclip` is sufficient for basic text injection. Use NSPasteboard if you need:
- Multiple data format support
- Better error handling
- More control over clipboard state

## Best Practices

### 1. Always Clear Before Setting
```python
pb.clearContents()
pb.setString_forType_(text, NSStringPboardType)
```

### 2. Check for Success
```python
success = pb.setString_forType_(text, NSStringPboardType)
if not success:
    print("Failed to update clipboard")
```

### 3. Handle None Returns
```python
text = pb.stringForType_(NSStringPboardType)
if text is None:
    text = ""  # Clipboard was empty
```

### 4. Preserve User Content
```python
original = pb.stringForType_(NSStringPboardType)
# ... use clipboard ...
pb.clearContents()
pb.setString_forType_(original, NSStringPboardType)
```

## Error Handling

```python
from AppKit import NSPasteboard, NSStringPboardType

def safe_clipboard_set(text: str) -> bool:
    """Safely set clipboard with error handling."""
    try:
        pb = NSPasteboard.generalPasteboard()
        pb.clearContents()

        success = pb.setString_forType_(text, NSStringPboardType)

        if not success:
            print("setString_forType_ returned False")
            return False

        # Verify it was set
        result = pb.stringForType_(NSStringPboardType)
        if result != text:
            print("Verification failed")
            return False

        return True

    except Exception as e:
        print(f"Error: {e}")
        return False
```

## Common Issues

### "NSPasteboard object has no attribute..."
Make sure you imported correctly:
```python
from AppKit import NSPasteboard, NSStringPboardType  # ✓ Correct
# not: from AppKit import *  # Can cause issues
```

### Unicode Handling
```python
# NSPasteboard handles Unicode correctly
pb = NSPasteboard.generalPasteboard()
pb.clearContents()
pb.setString_forType_('Unicode: 你好 🎉', NSStringPboardType)
```

### Empty Clipboard Returns None
```python
text = pb.stringForType_(NSStringPboardType)
# text can be None if clipboard is empty
safe_text = text if text is not None else ""
```

## Testing

```python
from AppKit import NSPasteboard, NSStringPboardType

def test_nspasteboard():
    """Test NSPasteboard operations."""
    pb = NSPasteboard.generalPasteboard()

    # Save original
    original = pb.stringForType_(NSStringPboardType)

    try:
        # Test write
        test_text = "Test content 123"
        pb.clearContents()
        success = pb.setString_forType_(test_text, NSStringPboardType)
        assert success, "Failed to set clipboard"

        # Test read
        result = pb.stringForType_(NSStringPboardType)
        assert result == test_text, f"Expected '{test_text}', got '{result}'"

        print("✓ NSPasteboard test passed")

    finally:
        # Restore original
        if original:
            pb.clearContents()
            pb.setString_forType_(original, NSStringPboardType)

test_nspasteboard()
```

## Integration Example

Complete injection module for macOS:

```python
from AppKit import NSPasteboard, NSStringPboardType
from pynput.keyboard import Controller, Key
import time

class ClipboardInjector:
    """Inject text using native macOS clipboard."""

    def __init__(self):
        self.pb = NSPasteboard.generalPasteboard()
        self.kb = Controller()

    def inject(self, text: str) -> bool:
        """Inject text into active app."""
        # Save state
        original = self.pb.stringForType_(NSStringPboardType)

        try:
            # Set clipboard
            self.pb.clearContents()
            if not self.pb.setString_forType_(text, NSStringPboardType):
                return False

            time.sleep(0.05)

            # Paste
            with self.kb.pressed(Key.cmd):
                self.kb.tap('v')

            time.sleep(0.1)

            return True

        finally:
            # Restore
            if original:
                self.pb.clearContents()
                self.pb.setString_forType_(original, NSStringPboardType)
```

---

**Documentation Source**: Apple Developer Documentation (NSPasteboard), PyObjC Documentation
