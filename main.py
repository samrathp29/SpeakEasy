#!/usr/bin/env python3
"""
SpeakEasy - macOS Voice-to-Text Dictation Tool

Pipeline: Hotkey → Audio Capture → ASR (Groq) → LLM Cleanup (Gemini) → Text Injection

Usage:
    1. Set API keys: export GROQ_API_KEY="..." and export GEMINI_API_KEY="..."
    2. Run: python main.py
    3. Press Cmd+Shift+Space to dictate
"""

import threading
from config.settings import load_config, get_api_key, validate_config
from modules.hotkey.listener import HotkeyManager
from modules.audio.capture import AudioCapture
from modules.asr.groq_whisper import GroqWhisperASR
from modules.llm.gemini_formatter import GeminiFormatter
from modules.context.macos_detector import ContextDetector
from modules.injection.clipboard_paste import TextInjector
from modules.ui.menu_bar import UIFeedback


class SpeakEasy:
    """Main orchestrator for SpeakEasy dictation system."""

    def __init__(self):
        """Initialize SpeakEasy and all modules."""
        print("SpeakEasy initializing...")

        # Load configuration
        try:
            self.config = load_config()
            validate_config()
            print("✓ Configuration loaded")
        except Exception as e:
            print(f"❌ Configuration error: {e}")
            raise

        # Initialize modules
        try:
            # Hotkey detection
            self.hotkey = HotkeyManager(self.config)

            # Audio capture
            self.audio = AudioCapture(self.config)

            # ASR (Speech-to-Text)
            self.asr = GroqWhisperASR(
                api_key=get_api_key("groq"),
                model=self.config["asr_model"]
            )
            print("✓ Groq Whisper ASR initialized")

            # LLM (Text Cleanup)
            self.llm = GeminiFormatter(
                api_key=get_api_key("gemini"),
                model=self.config["llm_model"]
            )
            print("✓ Gemini LLM initialized")

            # Context detection (optional, graceful fallback)
            try:
                self.context = ContextDetector()
                print("✓ Context detection initialized")
            except Exception as e:
                print(f"⚠️  Context detection unavailable: {e}")
                self.context = None

            # Text injection
            self.injector = TextInjector()

            # UI feedback (optional, graceful fallback)
            try:
                self.ui = UIFeedback()
                print("✓ Menu bar UI initialized")
            except Exception as e:
                print(f"⚠️  Menu bar UI unavailable: {e}")
                self.ui = None

            # Wire hotkey callbacks
            self.hotkey.on_press(self.start_recording)
            self.hotkey.on_release(self.process_recording)

            print("✓ All modules initialized")

        except Exception as e:
            print(f"❌ Initialization error: {e}")
            raise

    def start_recording(self):
        """Called when hotkey is pressed - start audio recording."""
        try:
            print("🎤 Recording...")
            if self.ui:
                self.ui.show_recording()
            self.audio.start()
        except Exception as e:
            print(f"❌ Failed to start recording: {e}")
            if self.ui:
                self.ui.show_error(f"Recording failed: {e}")

    def process_recording(self):
        """Called when hotkey is released - process audio and inject text in a background thread."""
        try:
            # Stop recording immediately to capture audio accurately
            audio_bytes = self.audio.stop()
            duration = self.audio.get_duration()
            print(f"⏹️  Stopped recording ({duration:.1f}s)")

            # Use a thread for the slow processing parts (ASR, LLM, Injection)
            processing_thread = threading.Thread(
                target=self._process_recording_task,
                args=(audio_bytes, duration)
            )
            processing_thread.start()
        except Exception as e:
            print(f"❌ Failed to stop recording: {e}")
            if self.ui:
                self.ui.show_error(str(e))

    def _process_recording_task(self, audio_bytes: bytes, duration: float):
        """Internal task for processing recording - runs in background thread."""
        try:
            # Check minimum audio length
            if len(audio_bytes) < 1000:
                print("⚠️  Audio too short, ignoring")
                if self.ui:
                    self.ui.show_idle()
                return

            # Show processing indicator
            if self.ui:
                self.ui.show_processing()

            # Transcribe audio
            print("⏳ Transcribing...")
            text = self.asr.transcribe(audio_bytes)

            if not text:
                print("⚠️  No transcription returned")
                if self.ui:
                    self.ui.show_idle()
                return

            print(f"📝 Transcribed: \"{text}\"")

            # Get active app context
            app_context = {}
            if self.context:
                try:
                    app_context = self.context.get_app_context()
                    print(f"📱 App: {app_context['app_name']} ({app_context['context_type']})")
                except Exception as e:
                    print(f"⚠️  Context detection failed: {e}")

            # Format text with LLM
            try:
                print("✨ Formatting...")
                formatted_text = self.llm.format_text(
                    raw_text=text,
                    context=app_context,
                    user_prefs=self.config
                )
                print(f"✨ Formatted: \"{formatted_text}\"")
            except Exception as e:
                print(f"⚠️  LLM formatting failed, using raw text: {e}")
                formatted_text = text

            # Inject text into active app
            success = self.injector.inject_text(formatted_text)

            if success:
                print("✅ Text injected!")
                if self.ui:
                    self.ui.show_complete()
            else:
                print("❌ Injection failed")
                if self.ui:
                    self.ui.show_error("Failed to inject text")

        except Exception as e:
            print(f"❌ Error: {e}")
            if self.ui:
                self.ui.show_error(str(e))

    def run(self):
        """Start SpeakEasy - blocking call."""
        print("\n" + "="*60)
        print("🎤 SpeakEasy is running!")
        print("="*60)
        print(f"Hotkey: {self.config['hotkey']}")
        print("Press the hotkey to start dictating...")
        print("Press Ctrl+C to exit")
        print("="*60 + "\n")

        # If UI is available, run hotkey listener in background thread
        # and let UI take the main thread (required by macOS)
        if self.ui and self.ui.app:
            print("Running with menu bar UI...")
            hotkey_thread = threading.Thread(target=self.hotkey.listen, daemon=True)
            hotkey_thread.start()
            self.ui.run()  # Blocking - runs menu bar app
        else:
            # No UI, run hotkey listener in main thread
            print("Running in console mode...")
            try:
                self.hotkey.listen()
            except KeyboardInterrupt:
                print("\n\n👋 SpeakEasy stopped. Goodbye!")


def main():
    """Entry point for SpeakEasy."""
    try:
        app = SpeakEasy()
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 SpeakEasy stopped. Goodbye!")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == "__main__":
    main()
