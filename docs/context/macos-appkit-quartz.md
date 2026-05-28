# macOS AppKit/Quartz - Active Window Detection

## Overview
Use PyObjC's AppKit and Quartz frameworks to detect the active application and window on macOS.

## Installation
```bash
pip install pyobjc-framework-Cocoa
pip install pyobjc-framework-Quartz
```

## Import
```python
from AppKit import NSWorkspace
from Quartz import CGWindowListCopyWindowInfo, kCGWindowListOptionOnScreenOnly, kCGNullWindowID
```

## Getting Active Application

### Using NSWorkspace

```python
from AppKit import NSWorkspace

def get_active_app():
    """Get the currently active application."""
    workspace = NSWorkspace.sharedWorkspace()
    active_app = workspace.activeApplication()

    return {
        'name': active_app['NSApplicationName'],
        'bundle_id': active_app['NSApplicationBundleIdentifier'],
        'pid': active_app['NSApplicationProcessIdentifier'],
        'path': active_app['NSApplicationPath']
    }

# Usage
app = get_active_app()
print(f"Active app: {app['name']}")
print(f"Bundle ID: {app['bundle_id']}")
```

### NSWorkspace API

#### `sharedWorkspace()`
Get the shared workspace object.

```python
workspace = NSWorkspace.sharedWorkspace()
```

#### `activeApplication()`
Get dictionary of active application info.

**Returns:** Dictionary with keys:
- `NSApplicationName` (str): App name (e.g., "Safari")
- `NSApplicationBundleIdentifier` (str): Bundle ID (e.g., "com.apple.Safari")
- `NSApplicationProcessIdentifier` (int): Process ID
- `NSApplicationPath` (str): Full path to app bundle

```python
active = workspace.activeApplication()
app_name = active['NSApplicationName']
bundle_id = active['NSApplicationBundleIdentifier']
```

#### `runningApplications()`
Get list of all running applications.

```python
workspace = NSWorkspace.sharedWorkspace()
running_apps = workspace.runningApplications()

for app in running_apps:
    print(app.localizedName())
```

## Getting Active Window (Advanced)

### Using Quartz

```python
from Quartz import (
    CGWindowListCopyWindowInfo,
    kCGWindowListOptionOnScreenOnly,
    kCGNullWindowID
)

def get_active_window():
    """Get the active window information."""
    # Get all on-screen windows
    windows = CGWindowListCopyWindowInfo(
        kCGWindowListOptionOnScreenOnly,
        kCGNullWindowID
    )

    for window in windows:
        # Look for window with layer 0 (active window)
        if window.get('kCGWindowLayer', 1) == 0:
            return {
                'title': window.get('kCGWindowName', ''),
                'owner': window.get('kCGWindowOwnerName', ''),
                'pid': window.get('kCGWindowOwnerPID', 0),
                'bounds': window.get('kCGWindowBounds', {}),
                'number': window.get('kCGWindowNumber', 0)
            }

    return None

# Usage
window = get_active_window()
if window:
    print(f"Active window: {window['title']}")
    print(f"Owner: {window['owner']}")
```

### Window Info Keys

| Key | Type | Description |
|-----|------|-------------|
| `kCGWindowName` | str | Window title |
| `kCGWindowOwnerName` | str | Application name |
| `kCGWindowOwnerPID` | int | Process ID |
| `kCGWindowNumber` | int | Window number |
| `kCGWindowLayer` | int | Window layer (0 = active) |
| `kCGWindowBounds` | dict | Window position/size |

## SpeakEasy Implementation

### Context Detector

```python
from AppKit import NSWorkspace
from typing import Dict, Optional

class MacOSContextDetector:
    """Detect active application on macOS."""

    # Map bundle IDs to app categories
    APP_CATEGORIES = {
        'com.apple.mail': 'email',
        'com.tinyspeck.slackmacgap': 'slack',
        'com.hnc.Discord': 'messaging',
        'com.tdesktop.Telegram': 'messaging',
        'com.apple.iChat': 'messaging',
        'com.apple.Safari': 'browser',
        'com.google.Chrome': 'browser',
        'com.microsoft.VSCode': 'code',
        'com.jetbrains.pycharm': 'code',
        'com.apple.Notes': 'notes',
        'com.notion.id': 'notes',
    }

    def __init__(self):
        self.workspace = NSWorkspace.sharedWorkspace()

    def get_active_app(self) -> str:
        """Get name of active application."""
        try:
            active = self.workspace.activeApplication()
            return active['NSApplicationName']
        except Exception as e:
            print(f"Error getting active app: {e}")
            return "Unknown"

    def get_app_context(self) -> Dict[str, str]:
        """
        Get context information about active app.

        Returns:
            dict with keys: 'app', 'bundle_id', 'category', 'tone'
        """
        try:
            active = self.workspace.activeApplication()
            app_name = active['NSApplicationName']
            bundle_id = active['NSApplicationBundleIdentifier']

            # Determine category
            category = self.APP_CATEGORIES.get(bundle_id, 'general')

            # Determine recommended tone
            tone = self._get_tone_for_category(category)

            return {
                'app': app_name,
                'bundle_id': bundle_id,
                'category': category,
                'tone': tone
            }

        except Exception as e:
            print(f"Error getting app context: {e}")
            return {
                'app': 'Unknown',
                'bundle_id': '',
                'category': 'general',
                'tone': 'neutral'
            }

    def _get_tone_for_category(self, category: str) -> str:
        """Map category to recommended tone."""
        tone_map = {
            'email': 'professional',
            'slack': 'professional',
            'messaging': 'casual',
            'code': 'technical',
            'notes': 'structured',
            'browser': 'neutral',
            'general': 'neutral'
        }
        return tone_map.get(category, 'neutral')

    def is_app_active(self, app_name: str) -> bool:
        """Check if specific app is active."""
        try:
            active = self.workspace.activeApplication()
            return active['NSApplicationName'].lower() == app_name.lower()
        except:
            return False

    def get_all_running_apps(self) -> list:
        """Get list of all running application names."""
        try:
            running = self.workspace.runningApplications()
            return [app.localizedName() for app in running if app.localizedName()]
        except Exception as e:
            print(f"Error getting running apps: {e}")
            return []
```

### Usage in SpeakEasy

```python
# In modules/context/detector.py
from .macos import MacOSContextDetector

class ContextDetector:
    def __init__(self):
        import platform
        if platform.system() == 'Darwin':
            self.detector = MacOSContextDetector()
        else:
            self.detector = None  # Use Windows/Linux detector

    def get_active_app(self) -> str:
        if self.detector:
            return self.detector.get_active_app()
        return "Unknown"

    def get_app_context(self) -> dict:
        if self.detector:
            return self.detector.get_app_context()
        return {'app': 'Unknown', 'tone': 'neutral'}

# Usage
detector = ContextDetector()
context = detector.get_app_context()

print(f"Active app: {context['app']}")
print(f"Recommended tone: {context['tone']}")
```

## Common App Bundle IDs

| Application | Bundle Identifier |
|-------------|------------------|
| Safari | `com.apple.Safari` |
| Chrome | `com.google.Chrome` |
| Firefox | `org.mozilla.firefox` |
| Slack | `com.tinyspeck.slackmacgap` |
| Discord | `com.hnc.Discord` |
| VS Code | `com.microsoft.VSCode` |
| PyCharm | `com.jetbrains.pycharm` |
| Mail | `com.apple.mail` |
| Messages | `com.apple.iChat` |
| Notes | `com.apple.Notes` |
| Notion | `com.notion.id` |
| Telegram | `com.tdesktop.Telegram` |
| Terminal | `com.apple.Terminal` |
| iTerm2 | `com.googlecode.iterm2` |

## Monitoring App Switches

### Using NSWorkspace Notifications

```python
from AppKit import NSWorkspace, NSWorkspaceDidActivateApplicationNotification
from Foundation import NSNotificationCenter

class AppSwitchMonitor:
    def __init__(self, callback):
        self.callback = callback
        self.workspace = NSWorkspace.sharedWorkspace()

        # Subscribe to app activation notifications
        nc = NSWorkspace.sharedWorkspace().notificationCenter()
        nc.addObserver_selector_name_object_(
            self,
            'appActivated:',
            NSWorkspaceDidActivateApplicationNotification,
            None
        )

    def appActivated_(self, notification):
        """Called when app switches."""
        app_info = notification.userInfo()
        app_name = app_info['NSWorkspaceApplicationKey'].localizedName()
        self.callback(app_name)

# Usage
def on_app_switch(app_name):
    print(f"Switched to: {app_name}")

monitor = AppSwitchMonitor(on_app_switch)
```

## Permissions

### macOS 10.14+ (Mojave and later)

Apps need **Accessibility** permissions to access window information.

**Request permissions:**
```python
from Quartz import AXIsProcessTrusted

def check_accessibility_permissions():
    """Check if app has accessibility permissions."""
    if not AXIsProcessTrusted():
        print("App needs Accessibility permissions")
        print("Go to: System Preferences > Security & Privacy > Privacy > Accessibility")
        return False
    return True

if not check_accessibility_permissions():
    # Prompt user or exit
    pass
```

**User must:**
1. Go to System Preferences
2. Security & Privacy → Privacy → Accessibility
3. Add your app (Terminal, PyCharm, or built app)
4. Check the checkbox to enable

## Best Practices

### 1. Cache NSWorkspace
```python
# ✓ Good: reuse workspace
self.workspace = NSWorkspace.sharedWorkspace()
app = self.workspace.activeApplication()

# ❌ Slow: create every time
app = NSWorkspace.sharedWorkspace().activeApplication()
```

### 2. Handle Exceptions
```python
try:
    active = workspace.activeApplication()
    app_name = active['NSApplicationName']
except KeyError:
    app_name = "Unknown"
except Exception as e:
    print(f"Error: {e}")
    app_name = "Unknown"
```

### 3. Use Bundle IDs for Matching
```python
# ✓ Good: bundle IDs are stable
if bundle_id == 'com.tinyspeck.slackmacgap':
    tone = 'professional'

# ❌ Fragile: app names can vary by localization
if app_name == 'Slack':  # May be localized
    tone = 'professional'
```

### 4. Provide Fallbacks
```python
def get_active_app_safe():
    """Get active app with fallback."""
    try:
        workspace = NSWorkspace.sharedWorkspace()
        active = workspace.activeApplication()
        return active['NSApplicationName']
    except:
        return "Unknown"
```

## Testing

```python
from AppKit import NSWorkspace

def test_context_detection():
    """Test active app detection."""
    workspace = NSWorkspace.sharedWorkspace()

    # Test active app
    active = workspace.activeApplication()
    print(f"✓ Active app: {active['NSApplicationName']}")
    print(f"✓ Bundle ID: {active['NSApplicationBundleIdentifier']}")

    # Test running apps
    running = workspace.runningApplications()
    print(f"✓ Found {len(running)} running apps")

    # Test specific app detection
    is_safari = active['NSApplicationBundleIdentifier'] == 'com.apple.Safari'
    print(f"✓ Safari active: {is_safari}")

test_context_detection()
```

## Performance

- **NSWorkspace queries**: Very fast (~0.001s)
- **CGWindowListCopyWindowInfo**: Slightly slower (~0.01s)
- **Recommendation**: Use NSWorkspace for app detection, only use Quartz if you need window titles

## Limitations

- Requires **Accessibility permissions** on macOS 10.14+
- Cannot detect active window in some full-screen apps
- Some apps may not report window titles
- Bundle IDs can change between app versions (rare)

---

**Documentation Source**: Apple Developer Documentation (NSWorkspace, Quartz), PyObjC Documentation
