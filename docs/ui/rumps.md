# rumps - macOS Menu Bar Apps

## Overview
**R**idiculously **U**ncomplicated **m**acOS **P**ython **S**tatusbar apps. Create native macOS menu bar applications with minimal code.

## Installation
```bash
pip install rumps
```

## Platform
**macOS only** (requires PyObjC)

## Quick Start

```python
import rumps

class MyApp(rumps.App):
    def __init__(self):
        super(MyApp, self).__init__("My App")
        self.menu = ["Say Hi", "Preferences"]

    @rumps.clicked("Say Hi")
    def say_hi(self, _):
        rumps.notification("Hello", "subtitle", "Hi there!")

    @rumps.clicked("Preferences")
    def prefs(self, _):
        rumps.alert("No preferences available")

if __name__ == "__main__":
    MyApp().run()
```

## rumps.App Class

### Initialization

```python
class MyApp(rumps.App):
    def __init__(self):
        super(MyApp, self).__init__(
            name="App Name",      # Title in menu bar
            title="📱",           # Icon/text in status bar
            icon="icon.png",      # Optional icon path
            template=True,        # Optional: template icon (monochrome)
            quit_button="Quit"    # Optional: None to remove quit button
        )
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | Required | App name (shown in menu) |
| `title` | str | None | Text/emoji shown in menu bar |
| `icon` | str/bytes | None | Path to icon or icon data |
| `template` | bool | False | Use template rendering (monochrome) |
| `quit_button` | str/None | "Quit" | Quit menu text (None = no quit) |
| `menu` | list | None | Initial menu items |

## Menu Items

### Creating Menu Items

```python
class MyApp(rumps.App):
    def __init__(self):
        super(MyApp, self).__init__("My App")

        # Simple list of strings
        self.menu = ["Item 1", "Item 2", "Item 3"]

        # Or create MenuItem objects
        self.menu = [
            rumps.MenuItem("Item 1", callback=self.item1_clicked),
            rumps.MenuItem("Item 2", key="2"),  # Keyboard shortcut
            None,  # Separator
            rumps.MenuItem("Toggle", callback=self.toggle)
        ]
```

### MenuItem Class

```python
menu_item = rumps.MenuItem(
    title="Menu Title",
    callback=my_function,     # Function to call when clicked
    key="t",                  # Keyboard shortcut (Cmd+T)
    icon="icon.png"           # Optional icon for this item
)
```

### Decorators (Recommended)

```python
class MyApp(rumps.App):
    @rumps.clicked("Start Recording")
    def start(self, sender):
        print("Recording started")
        sender.title = "Stop Recording"  # Change menu text

    @rumps.clicked("Settings")
    def settings(self, _):
        rumps.alert("Settings dialog")
```

## Dynamic Menu Updates

### Change Menu Item Title
```python
@rumps.clicked("Toggle")
def toggle(self, sender):
    if sender.title == "Toggle":
        sender.title = "Toggled!"
    else:
        sender.title = "Toggle"
```

### Add/Remove Menu Items
```python
# Add item
self.menu.add(rumps.MenuItem("New Item"))

# Remove item
del self.menu["Item Name"]

# Clear all
self.menu.clear()
```

### Checkable Items
```python
@rumps.clicked("Enable Feature")
def toggle_feature(self, sender):
    sender.state = not sender.state  # Toggle checkmark
```

## Notifications

```python
rumps.notification(
    title="Notification Title",
    subtitle="Subtitle text",
    message="The main notification message",
    sound=True  # Play sound (default: False)
)
```

**Example:**
```python
@rumps.clicked("Notify")
def notify(self, _):
    rumps.notification(
        "SpeakEasy",
        "Recording Complete",
        "Transcription has been inserted",
        sound=True
    )
```

## Alerts & Dialogs

### Alert Dialog
```python
response = rumps.alert(
    title="Alert Title",
    message="Alert message text",
    ok="OK",              # OK button text
    cancel="Cancel",      # Cancel button text (None = no cancel)
    other="Other Option"  # Third button (optional)
)

# response is 1 (OK), 0 (Cancel), or -1 (Other)
```

### Window with Input
```python
response = rumps.Window(
    title="Enter Text",
    message="Please enter your name:",
    default_text="",       # Pre-filled text
    ok="Submit",
    cancel="Cancel",
    dimensions=(320, 60)   # Width, height
).run()

if response.clicked:
    print(f"User entered: {response.text}")
```

## SpeakEasy Implementation

### Status Bar App with Recording Indicator

```python
import rumps
import threading

class SpeakEasyApp(rumps.App):
    def __init__(self, speakeasy_instance):
        super(SpeakEasyApp, self).__init__(
            "SpeakEasy",
            title="🎤",  # Microphone emoji
            quit_button=None  # Custom quit handling
        )

        self.speakeasy = speakeasy_instance
        self.is_recording = False

        # Build menu
        self.menu = [
            rumps.MenuItem("Status: Ready", callback=None),  # Non-clickable status
            None,  # Separator
            rumps.MenuItem("Start/Stop: ⌘⇧Space", callback=None),  # Shortcut hint
            None,
            "Preferences",
            "Quit"
        ]

    @rumps.clicked("Preferences")
    def preferences(self, _):
        rumps.alert("Preferences", "Feature coming soon!")

    @rumps.clicked("Quit")
    def quit_app(self, _):
        response = rumps.alert(
            "Quit SpeakEasy?",
            "Are you sure you want to quit?",
            ok="Quit",
            cancel="Cancel"
        )
        if response == 1:
            rumps.quit_application()

    def show_recording(self):
        """Update UI to show recording state."""
        self.is_recording = True
        self.title = "🔴"  # Red dot
        self.menu["Status: Ready"].title = "Status: Recording..."

    def show_processing(self):
        """Update UI to show processing state."""
        self.title = "⏳"  # Hourglass
        self.menu["Status: Ready"].title = "Status: Processing..."

    def show_ready(self):
        """Update UI to show ready state."""
        self.is_recording = False
        self.title = "🎤"
        self.menu["Status: Ready"].title = "Status: Ready"

    def show_error(self, message: str):
        """Show error notification."""
        rumps.notification(
            "SpeakEasy Error",
            "An error occurred",
            message,
            sound=True
        )
        self.show_ready()

    def run_in_background(self):
        """Run the app in a separate thread."""
        thread = threading.Thread(target=self.run, daemon=True)
        thread.start()
```

### Usage
```python
# In main.py
from ui import SpeakEasyApp

class SpeakEasy:
    def __init__(self):
        # ... initialize modules ...
        self.ui = SpeakEasyApp(self)

    def start_recording(self):
        self.ui.show_recording()
        # ... recording logic ...

    def process_recording(self):
        self.ui.show_processing()
        # ... processing logic ...
        self.ui.show_ready()

if __name__ == "__main__":
    app = SpeakEasy()
    app.ui.run()  # Blocks and runs menu bar app
```

## Icons

### Setting Icon

```python
class MyApp(rumps.App):
    def __init__(self):
        super(MyApp, self).__init__("My App", icon="icon.png")

    def change_icon(self):
        self.icon = "new_icon.png"  # Update dynamically
```

### Icon Formats
- **PNG** (recommended)
- **ICNS** (macOS native)
- **Template icons**: Black/transparent images that adapt to light/dark mode

### Template Icons
```python
class MyApp(rumps.App):
    def __init__(self):
        super(MyApp, self).__init__(
            "My App",
            icon="template_icon.png",
            template=True  # Enable template mode
        )
```

**Template icon requirements:**
- Black shapes on transparent background
- Will automatically adapt to dark mode
- Recommended size: 22x22 pixels @2x

## Keyboard Shortcuts

Add shortcuts to menu items:

```python
menu_item = rumps.MenuItem("New", key="n")  # Cmd+N
menu_item = rumps.MenuItem("Save", key="s")  # Cmd+S
```

**Note**: Shortcuts only work when menu is open. For global hotkeys, use `pynput`.

## Timers

Run periodic tasks:

```python
class MyApp(rumps.App):
    def __init__(self):
        super(MyApp, self).__init__("My App")

        # Create timer (runs every 1 second)
        self.timer = rumps.Timer(self.update_status, 1)
        self.timer.start()

    def update_status(self, _):
        """Called every second."""
        # Update menu or perform background task
        pass
```

### Timer Methods
```python
timer = rumps.Timer(callback, interval)
timer.start()   # Start timer
timer.stop()    # Stop timer
timer.interval = 5  # Change interval to 5 seconds
```

## Best Practices

### 1. Use Emojis for Quick Icons
```python
self.title = "🎤"  # Microphone
self.title = "🔴"  # Recording
self.title = "⏳"  # Processing
self.title = "✅"  # Success
```

### 2. Provide Status Feedback
```python
self.menu["Status"].title = "Status: Recording..."
rumps.notification("Task Complete", "", "Your task finished successfully")
```

### 3. Non-Blocking Operations
```python
@rumps.clicked("Heavy Task")
def heavy_task(self, _):
    def run_task():
        # Long-running operation
        time.sleep(10)

    threading.Thread(target=run_task, daemon=True).start()
    rumps.notification("Task Started", "", "Running in background")
```

### 4. Handle Quit Gracefully
```python
@rumps.clicked("Quit")
def quit_app(self, _):
    # Clean up resources
    self.cleanup()
    rumps.quit_application()
```

## Common Patterns

### Toggle State
```python
@rumps.clicked("Enable")
def toggle(self, sender):
    sender.state = not sender.state
    if sender.state:
        sender.title = "Disable"
    else:
        sender.title = "Enable"
```

### Submenu
```python
self.menu = [
    rumps.MenuItem("File", [
        "Open",
        "Save",
        None,
        "Quit"
    ])
]
```

### Update Menu Bar Title
```python
def update_title(self, text):
    self.title = text  # Updates menu bar immediately
```

## Debugging

Enable debug mode:
```python
if __name__ == "__main__":
    rumps.debug_mode(True)  # Print debug info
    MyApp().run()
```

## Creating Standalone App

Use py2app to create distributable app:

```python
# setup.py
from setuptools import setup

APP = ['speakeasy_ui.py']
OPTIONS = {
    'argv_emulation': True,
    'plist': {
        'LSUIElement': True,  # Hide from Dock (menu bar only)
    },
    'packages': ['rumps'],
}

setup(
    app=APP,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
```

Build:
```bash
python setup.py py2app
```

---

**Documentation Source**: https://github.com/jaredks/rumps, https://rumps.readthedocs.org
