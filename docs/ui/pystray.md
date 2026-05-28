# pystray - Cross-Platform System Tray Icons

## Overview
Create system tray icons for Windows, macOS, and Linux with a unified API.

## Installation
```bash
pip install pystray
```

### Platform Requirements

- **Windows**: No additional requirements
- **macOS**: Requires `pyobjc` (installed automatically)
- **Linux**: Requires `python3-gi` and either:
  - AppIndicator3 (Ubuntu/GNOME)
  - `python3-xlib` (fallback)

## Quick Start

```python
from PIL import Image
import pystray

# Create icon image
icon_image = Image.new('RGB', (64, 64), color='red')

# Create tray icon
icon = pystray.Icon(
    name="My App",
    icon=icon_image,
    title="My Application"
)

# Run (blocking)
icon.run()
```

## Icon Class

### Initialization

```python
pystray.Icon(
    name="app_name",        # Unique identifier
    icon=icon_image,        # PIL Image object
    title="Display Title",  # Tooltip text
    menu=menu              # Optional menu
)
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | str | Yes | Unique application identifier |
| `icon` | PIL.Image | Yes | Icon image (PIL Image object) |
| `title` | str | No | Tooltip text on hover |
| `menu` | Menu | No | Context menu |

## Creating Icons

### From PIL Image
```python
from PIL import Image
import pystray

# Create colored square
image = Image.new('RGB', (64, 64), color='blue')

icon = pystray.Icon("myapp", image, "My App")
```

### From File
```python
from PIL import Image
import pystray

# Load from file
image = Image.open("icon.png")

icon = pystray.Icon("myapp", image, "My App")
```

### Simple Text Icon
```python
from PIL import Image, ImageDraw, ImageFont
import pystray

def create_text_icon(text):
    """Create icon with text."""
    image = Image.new('RGB', (64, 64), color='white')
    draw = ImageDraw.Draw(image)

    # Draw text centered
    draw.text((32, 32), text, fill='black', anchor='mm')

    return image

icon = pystray.Icon("myapp", create_text_icon("W"), "SpeakEasy")
```

## Menus

### Creating Menus

```python
from pystray import Icon, Menu, MenuItem
from PIL import Image

def on_clicked(icon, item):
    print(f"Clicked: {item}")

menu = Menu(
    MenuItem("Show", on_clicked),
    MenuItem("Hide", on_clicked),
    Menu.SEPARATOR,
    MenuItem("Quit", lambda: icon.stop())
)

icon = Icon("myapp", image, "My App", menu=menu)
```

### MenuItem Parameters

```python
MenuItem(
    text="Menu Text",              # Menu item text
    action=callback_function,      # Function to call when clicked
    checked=lambda item: True,     # Optional: checkmark function
    radio=False,                   # Optional: radio button
    default=False,                 # Optional: bold text
    visible=True,                  # Optional: visibility
    enabled=True                   # Optional: enabled state
)
```

### Separator
```python
from pystray import Menu

menu = Menu(
    MenuItem("Item 1", action1),
    Menu.SEPARATOR,  # Horizontal line
    MenuItem("Item 2", action2)
)
```

### Checkable Items
```python
class App:
    def __init__(self):
        self.enabled = False

    def toggle(self, icon, item):
        self.enabled = not self.enabled

    def get_menu(self):
        return Menu(
            MenuItem(
                "Enable Feature",
                self.toggle,
                checked=lambda item: self.enabled
            )
        )
```

### Submenus
```python
menu = Menu(
    MenuItem("File", Menu(
        MenuItem("Open", open_file),
        MenuItem("Save", save_file)
    )),
    MenuItem("Quit", quit_app)
)
```

## Icon Methods

### `run()`
Start the icon (blocking).

```python
icon.run()  # Blocks until icon.stop() is called
```

### `run_detached()`
Start in background thread (non-blocking).

```python
icon.run_detached()
# Continue with other code...
```

### `stop()`
Stop the icon and remove from system tray.

```python
icon.stop()
```

### Update Icon Properties

```python
# Change icon image
icon.icon = new_image

# Change title (tooltip)
icon.title = "New Title"

# Update menu
icon.menu = new_menu

# Make icon visible/invisible
icon.visible = True
icon.visible = False
```

### Notifications (macOS)

```python
icon.notify("Notification message", "Title")
```

**Note**: Notifications only work on macOS.

## SpeakEasy Implementation

### System Tray App

```python
from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw
import threading

class SpeakEasyTray:
    def __init__(self, speakeasy_instance):
        self.speakeasy = speakeasy_instance
        self.icon = None
        self.is_recording = False

        # Create icons
        self.icon_ready = self.create_icon("🎤", (100, 200, 255))
        self.icon_recording = self.create_icon("🔴", (255, 50, 50))
        self.icon_processing = self.create_icon("⏳", (255, 200, 50))

    def create_icon(self, emoji, color):
        """Create a simple colored icon with emoji."""
        image = Image.new('RGB', (64, 64), color=color)
        draw = ImageDraw.Draw(image)

        # Draw emoji text (if font supports it)
        try:
            draw.text((32, 32), emoji, fill='white', anchor='mm')
        except:
            # Fallback: just colored square
            pass

        return image

    def create_menu(self):
        """Create context menu."""
        return Menu(
            MenuItem("Status: Ready", None, enabled=False),
            Menu.SEPARATOR,
            MenuItem("Hotkey: Cmd+Shift+Space", None, enabled=False),
            Menu.SEPARATOR,
            MenuItem("Preferences", self.show_preferences),
            MenuItem("Quit", self.quit_app)
        )

    def show_preferences(self, icon, item):
        """Show preferences dialog."""
        # Could open tkinter/PyQt dialog
        print("Preferences clicked")

    def quit_app(self, icon, item):
        """Quit the application."""
        icon.stop()
        # Clean up SpeakEasy resources
        self.speakeasy.cleanup()

    def show_recording(self):
        """Update icon to show recording state."""
        if self.icon:
            self.icon.icon = self.icon_recording
            self.icon.title = "SpeakEasy - Recording..."
            self.update_status("Status: Recording...")

    def show_processing(self):
        """Update icon to show processing state."""
        if self.icon:
            self.icon.icon = self.icon_processing
            self.icon.title = "SpeakEasy - Processing..."
            self.update_status("Status: Processing...")

    def show_ready(self):
        """Update icon to show ready state."""
        if self.icon:
            self.icon.icon = self.icon_ready
            self.icon.title = "SpeakEasy - Ready"
            self.update_status("Status: Ready")

    def update_status(self, status_text):
        """Update status menu item."""
        if self.icon and self.icon.menu:
            # Rebuild menu with new status
            self.icon.menu = Menu(
                MenuItem(status_text, None, enabled=False),
                Menu.SEPARATOR,
                MenuItem("Hotkey: Cmd+Shift+Space", None, enabled=False),
                Menu.SEPARATOR,
                MenuItem("Preferences", self.show_preferences),
                MenuItem("Quit", self.quit_app)
            )

    def run(self):
        """Start the tray icon (blocking)."""
        self.icon = Icon(
            "speakeasy",
            self.icon_ready,
            "SpeakEasy - Ready",
            self.create_menu()
        )
        self.icon.run()

    def run_detached(self):
        """Start the tray icon in background."""
        self.icon = Icon(
            "speakeasy",
            self.icon_ready,
            "SpeakEasy - Ready",
            self.create_menu()
        )
        threading.Thread(target=self.icon.run, daemon=True).start()
```

### Usage
```python
# In main.py
from ui import SpeakEasyTray

class SpeakEasy:
    def __init__(self):
        # ... init other modules ...
        self.tray = SpeakEasyTray(self)

    def start_recording(self):
        self.tray.show_recording()
        # ... recording logic ...

    def run(self):
        # Start tray icon (blocking)
        self.tray.run()

if __name__ == "__main__":
    app = SpeakEasy()
    app.run()
```

## Advanced Features

### Dynamic Icon Updates

```python
import time
import threading

def update_icon_periodically(icon):
    """Change icon color periodically."""
    colors = ['red', 'green', 'blue']
    i = 0

    while True:
        image = Image.new('RGB', (64, 64), color=colors[i])
        icon.icon = image
        i = (i + 1) % len(colors)
        time.sleep(1)

icon = Icon("myapp", initial_image, "My App")

# Start update thread
threading.Thread(target=update_icon_periodically, args=(icon,), daemon=True).start()

icon.run()
```

### Action on Icon Click

```python
def on_click(icon, item):
    """Handle icon click (not menu click)."""
    print("Icon clicked!")

icon = Icon("myapp", image, "My App")
icon.on_activate = on_click  # Left click handler
icon.run()
```

## Platform Differences

| Feature | Windows | macOS | Linux |
|---------|---------|-------|-------|
| System tray | ✅ | ✅ | ✅ |
| Notifications | ❌ | ✅ | ❌ |
| Icon updates | ✅ | ✅ | ✅ |
| Menu | ✅ | ✅ | ✅ |
| On-click action | ✅ | ✅ | ✅ |

## Best Practices

### 1. Use 64x64 Icons
```python
image = Image.new('RGB', (64, 64), color='blue')  # Good size
```

### 2. Provide Visual Feedback
```python
# Different icons for different states
icon_idle = Image.open("icon_idle.png")
icon_active = Image.open("icon_active.png")

# Update based on state
icon.icon = icon_active if is_active else icon_idle
```

### 3. Keep Menu Simple
```python
# ✓ Good: clear, concise
menu = Menu(
    MenuItem("Start", start),
    MenuItem("Stop", stop),
    MenuItem("Quit", quit)
)

# ❌ Avoid: too many items
menu = Menu(*[MenuItem(f"Item {i}", lambda: None) for i in range(50)])
```

### 4. Handle Quit Properly
```python
def quit_app(icon, item):
    # Clean up resources
    cleanup()
    # Stop icon
    icon.stop()
```

### 5. Use run_detached() for GUIs
```python
# If you have a GUI framework
icon.run_detached()  # Non-blocking

# Run your GUI event loop
gui_app.mainloop()
```

## Error Handling

```python
try:
    icon = Icon("myapp", image, "My App", menu)
    icon.run()
except Exception as e:
    print(f"Error running tray icon: {e}")
```

## Testing

```python
from pystray import Icon, Menu, MenuItem
from PIL import Image

def test_icon():
    """Test system tray icon."""
    image = Image.new('RGB', (64, 64), color='green')

    def on_test(icon, item):
        print("✓ Menu item clicked")

    def on_quit(icon, item):
        print("✓ Quitting")
        icon.stop()

    menu = Menu(
        MenuItem("Test", on_test),
        MenuItem("Quit", on_quit)
    )

    icon = Icon("test", image, "Test Icon", menu)
    icon.run()

test_icon()
```

## Example: Complete App

```python
from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw
import threading
import time

class TrayApp:
    def __init__(self):
        self.icon = None
        self.running = False

    def create_image(self, color):
        """Create icon image."""
        image = Image.new('RGB', (64, 64), color=color)
        draw = ImageDraw.Draw(image)
        draw.ellipse((16, 16, 48, 48), fill='white')
        return image

    def start_task(self, icon, item):
        """Start background task."""
        self.running = True
        threading.Thread(target=self.background_task, daemon=True).start()
        print("Task started")

    def stop_task(self, icon, item):
        """Stop background task."""
        self.running = False
        print("Task stopped")

    def background_task(self):
        """Simulated background task."""
        while self.running:
            self.icon.icon = self.create_image('green')
            time.sleep(1)
            self.icon.icon = self.create_image('blue')
            time.sleep(1)

    def quit_app(self, icon, item):
        """Quit application."""
        self.running = False
        icon.stop()

    def run(self):
        """Run the tray application."""
        menu = Menu(
            MenuItem("Start", self.start_task),
            MenuItem("Stop", self.stop_task),
            Menu.SEPARATOR,
            MenuItem("Quit", self.quit_app)
        )

        self.icon = Icon(
            "myapp",
            self.create_image('red'),
            "My Tray App",
            menu
        )

        self.icon.run()

if __name__ == "__main__":
    app = TrayApp()
    app.run()
```

---

**Documentation Source**: https://pystray.readthedocs.io/
