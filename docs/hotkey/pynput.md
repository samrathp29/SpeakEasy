# pynput - Keyboard Monitoring & Hotkeys

## Overview
Cross-platform library for monitoring and controlling keyboard input, perfect for global hotkey detection.

## Installation
```bash
pip install pynput
```

## Import
```python
from pynput import keyboard
```

## Keyboard Listener

### Basic Listener
```python
from pynput import keyboard

def on_press(key):
    try:
        print(f'Key pressed: {key.char}')
    except AttributeError:
        print(f'Special key pressed: {key}')

def on_release(key):
    print(f'Key released: {key}')
    if key == keyboard.Key.esc:
        return False  # Stop listener

# Start listening
with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
    listener.join()
```

### Listener Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `on_press` | function | None | Called when key is pressed |
| `on_release` | function | None | Called when key is released |
| `suppress` | bool | False | Suppress key events from other apps |

### Key Types

**Regular keys** (alphanumeric):
```python
def on_press(key):
    try:
        char = key.char  # 'a', 'b', '1', etc.
    except AttributeError:
        # Special key without .char attribute
        pass
```

**Special keys**:
```python
keyboard.Key.space
keyboard.Key.enter
keyboard.Key.esc
keyboard.Key.tab
keyboard.Key.backspace
keyboard.Key.shift
keyboard.Key.shift_l  # Left shift
keyboard.Key.shift_r  # Right shift
keyboard.Key.ctrl
keyboard.Key.ctrl_l
keyboard.Key.ctrl_r
keyboard.Key.alt
keyboard.Key.alt_l
keyboard.Key.alt_r
keyboard.Key.cmd  # macOS Command key
keyboard.Key.cmd_l
keyboard.Key.cmd_r
```

## Global Hotkeys (Recommended for SpeakEasy)

### `GlobalHotKeys` Class

Easiest way to detect specific key combinations:

```python
from pynput import keyboard

def on_activate_h():
    print('Hotkey <ctrl>+<alt>+h activated!')

def on_activate_space():
    print('Hotkey <cmd>+<shift>+<space> activated!')

# Define hotkeys
with keyboard.GlobalHotKeys({
    '<ctrl>+<alt>+h': on_activate_h,
    '<cmd>+<shift>+<space>': on_activate_space
}) as hotkeys:
    hotkeys.join()
```

### Hotkey String Format

Format: `<modifier>+<modifier>+<key>`

**Modifiers:**
- `<ctrl>` - Control key (cross-platform)
- `<alt>` - Alt key (Option on macOS)
- `<shift>` - Shift key
- `<cmd>` - Command key (macOS only)

**Examples:**
```python
'<ctrl>+<alt>+h'           # Ctrl+Alt+H
'<cmd>+<shift>+<space>'    # Cmd+Shift+Space (macOS)
'<ctrl>+<shift>+s'         # Ctrl+Shift+S
'<alt>+f4'                 # Alt+F4
```

### HotKey Class (Advanced)

For press/release tracking:

```python
from pynput import keyboard

def on_activate():
    print('Hotkey activated!')

def for_canonical(f):
    return lambda k: f(listener.canonical(k))

hotkey = keyboard.HotKey(
    keyboard.HotKey.parse('<ctrl>+<alt>+h'),
    on_activate
)

with keyboard.Listener(
    on_press=for_canonical(hotkey.press),
    on_release=for_canonical(hotkey.release)
) as listener:
    listener.join()
```

## SpeakEasy Implementation

### Hotkey Manager with Press/Release

```python
from pynput import keyboard
from typing import Callable

class HotkeyManager:
    def __init__(self, hotkey_combo: str = '<cmd>+<shift>+<space>'):
        self.hotkey_combo = hotkey_combo
        self.on_press_callback = None
        self.on_release_callback = None
        self.listener = None
        self._is_pressed = False

    def on_press(self, callback: Callable):
        """Register callback for hotkey press."""
        self.on_press_callback = callback

    def on_release(self, callback: Callable):
        """Register callback for hotkey release."""
        self.on_release_callback = callback

    def _handle_activate(self):
        """Called when hotkey is pressed."""
        if not self._is_pressed:
            self._is_pressed = True
            if self.on_press_callback:
                self.on_press_callback()

    def _handle_deactivate(self):
        """Called when hotkey is released."""
        if self._is_pressed:
            self._is_pressed = False
            if self.on_release_callback:
                self.on_release_callback()

    def listen(self):
        """Start listening for hotkeys (blocking)."""
        hotkey = keyboard.HotKey(
            keyboard.HotKey.parse(self.hotkey_combo),
            self._handle_activate
        )

        def on_press(key):
            hotkey.press(self.listener.canonical(key))

        def on_release(key):
            hotkey.release(self.listener.canonical(key))
            # Check if all keys released
            if not any(hotkey._state.values()):
                self._handle_deactivate()

        with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
            self.listener = listener
            listener.join()
```

### Simpler Toggle-Based Hotkey

```python
from pynput import keyboard

class SimpleHotkeyManager:
    def __init__(self, hotkey: str = '<cmd>+<shift>+<space>'):
        self.hotkey = hotkey
        self.callback = None
        self.is_recording = False

    def on_activate(self, callback):
        """Register callback for hotkey press (toggle)."""
        self.callback = callback

    def _toggle(self):
        """Toggle recording state."""
        self.is_recording = not self.is_recording
        if self.callback:
            self.callback(self.is_recording)

    def listen(self):
        """Start listening (blocking)."""
        with keyboard.GlobalHotKeys({self.hotkey: self._toggle}) as h:
            h.join()
```

### Usage Example

```python
# Create hotkey manager
hotkey = HotkeyManager('<cmd>+<shift>+<space>')

# Register callbacks
hotkey.on_press(lambda: print("Recording started!"))
hotkey.on_release(lambda: print("Recording stopped!"))

# Start listening (blocking)
hotkey.listen()
```

## Non-Blocking Listener

For integration with event loops:

```python
from pynput import keyboard

def on_press(key):
    print(f'Key: {key}')

# Non-blocking
listener = keyboard.Listener(on_press=on_press)
listener.start()

# Your main loop continues here
import time
time.sleep(10)

# Stop when done
listener.stop()
```

## Stopping the Listener

### Return False from Callback
```python
def on_release(key):
    if key == keyboard.Key.esc:
        return False  # Stop listener
```

### Call stop() method
```python
listener = keyboard.Listener(...)
listener.start()

# Later...
listener.stop()
```

### Raise StopException
```python
from pynput.keyboard import Listener, Key
from pynput import keyboard

def on_release(key):
    if key == Key.esc:
        raise keyboard.Listener.StopException

listener = Listener(on_release=on_release)
listener.start()
```

## Key Normalization

Use `canonical()` to normalize modifier keys:

```python
listener = keyboard.Listener(...)

def on_press(key):
    canonical_key = listener.canonical(key)
    # canonical_key will be Key.shift (not Key.shift_l or Key.shift_r)
```

## Platform-Specific Keys

### macOS
```python
keyboard.Key.cmd         # Command key
keyboard.Key.cmd_l       # Left Command
keyboard.Key.cmd_r       # Right Command
```

### Windows/Linux
```python
keyboard.Key.alt         # Alt key
keyboard.Key.ctrl        # Control key
```

## Best Practices

### 1. Use GlobalHotKeys for Simple Cases
```python
# ✓ Simple and clean
with keyboard.GlobalHotKeys({'<cmd>+<shift>+<space>': callback}) as h:
    h.join()
```

### 2. Handle Exceptions in Callbacks
```python
def on_press(key):
    try:
        # Your code here
        pass
    except Exception as e:
        print(f"Error in callback: {e}")
```

### 3. Cleanup Resources
```python
try:
    listener = keyboard.Listener(...)
    listener.start()
    # ... your code ...
finally:
    listener.stop()
```

### 4. Don't Block in Callbacks
```python
# ❌ Bad: blocking operation
def on_press(key):
    time.sleep(5)  # Blocks all keyboard events!

# ✓ Good: queue and process separately
import queue
key_queue = queue.Queue()

def on_press(key):
    key_queue.put(key)  # Fast, non-blocking
```

### 5. Use Canonical Keys with HotKey
```python
def for_canonical(f):
    return lambda k: f(listener.canonical(k))

hotkey.press = for_canonical(hotkey.press)
```

## Error Handling

### Listener Thread Errors
```python
from pynput import keyboard

class MyException(Exception):
    pass

def on_press(key):
    if key == keyboard.Key.esc:
        raise MyException(key)

with keyboard.Listener(on_press=on_press) as listener:
    try:
        listener.join()
    except MyException as e:
        print(f'{e.args[0]} was pressed')
```

## Common Issues

### "Listener doesn't detect hotkeys"
- **Cause**: App doesn't have accessibility permissions
- **Fix (macOS)**: System Preferences → Security & Privacy → Privacy → Accessibility → Add your app/terminal

### "Hotkeys work in terminal but not as app"
- **Cause**: Missing permissions
- **Fix**: Request accessibility permissions programmatically or document requirements

### "Listener stops unexpectedly"
- **Cause**: Exception in callback
- **Fix**: Wrap callback code in try/except

## Testing Hotkeys

Quick test script:

```python
from pynput import keyboard

print("Testing hotkey: <cmd>+<shift>+<space>")
print("Press ESC to exit")

def on_activate():
    print("✓ Hotkey detected!")

def on_press(key):
    if key == keyboard.Key.esc:
        print("Exiting...")
        return False

hotkey = keyboard.HotKey(
    keyboard.HotKey.parse('<cmd>+<shift>+<space>'),
    on_activate
)

with keyboard.Listener(
    on_press=lambda k: (hotkey.press(listener.canonical(k)), on_press(k))[1],
    on_release=lambda k: hotkey.release(listener.canonical(k))
) as listener:
    listener.join()
```

## Performance Considerations

1. **Lightweight callbacks**: Keep callback functions fast
2. **Separate threads**: Process heavy tasks in separate threads
3. **Single listener**: Don't create multiple listeners
4. **Clean shutdown**: Always stop listener when done

---

**Documentation Source**: https://pynput.readthedocs.io/en/latest/keyboard.html
