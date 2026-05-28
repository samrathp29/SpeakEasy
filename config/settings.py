"""
Configuration management for SpeakEasy.

Handles loading/saving user preferences and API key management.
API keys are stored in environment variables for security.
"""

import json
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


# Default configuration
DEFAULT_CONFIG = {
    "hotkey": "shift",
    "asr_provider": "groq",
    "asr_model": "whisper-large-v3-turbo",
    "llm_provider": "gemini",
    "llm_model": "gemini-2.5-flash",
    "personal_dictionary": [],
    "snippets": {},
    "style_preferences": {
        "capitalization": "standard",
        "prefer_dashes": True,
        "emoji": False
    }
}


def get_config_path() -> Path:
    """Get path to user_prefs.json in config directory."""
    return Path(__file__).parent / "user_prefs.json"


def load_config() -> dict:
    """
    Load user preferences from config/user_prefs.json.

    Creates default config file if it doesn't exist.

    Returns:
        dict: User configuration
    """
    config_path = get_config_path()

    if not config_path.exists():
        # Create default config
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()

    try:
        with open(config_path, 'r') as f:
            config = json.load(f)

        # Validate and merge with defaults
        validated_config = DEFAULT_CONFIG.copy()
        validated_config.update(config)

        return validated_config

    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in config file: {e}")
    except Exception as e:
        raise RuntimeError(f"Failed to load config: {e}")


def save_config(config: dict) -> None:
    """
    Save configuration to config/user_prefs.json.

    Args:
        config: Configuration dictionary to save
    """
    config_path = get_config_path()

    try:
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        raise RuntimeError(f"Failed to save config: {e}")


def get_user_prefs() -> dict:
    """
    Get all user preferences.

    Returns:
        dict: User configuration
    """
    return load_config()


def get_api_key(provider: str) -> Optional[str]:
    """
    Get API key from environment variables.

    Args:
        provider: API provider name ('groq' or 'gemini')

    Returns:
        str: API key if found, None otherwise

    Raises:
        ValueError: If API key not found in environment
    """
    env_var_map = {
        "groq": "GROQ_API_KEY",
        "gemini": "GEMINI_API_KEY"
    }

    env_var = env_var_map.get(provider.lower())
    if not env_var:
        raise ValueError(f"Unknown provider: {provider}")

    api_key = os.environ.get(env_var)
    if not api_key:
        raise ValueError(
            f"{env_var} not found in environment. "
            f"Set it with: export {env_var}='your-key'"
        )

    return api_key


def add_to_dictionary(word: str) -> None:
    """
    Add word to personal dictionary.

    Args:
        word: Word to add to dictionary
    """
    config = load_config()

    if "personal_dictionary" not in config:
        config["personal_dictionary"] = []

    if word not in config["personal_dictionary"]:
        config["personal_dictionary"].append(word)
        save_config(config)


def get_snippet(trigger: str) -> Optional[str]:
    """
    Get snippet expansion for trigger phrase.

    Args:
        trigger: Trigger phrase

    Returns:
        str: Snippet text if found, None otherwise
    """
    config = load_config()
    return config.get("snippets", {}).get(trigger)


def validate_config() -> bool:
    """
    Validate configuration and check for required API keys.

    Returns:
        bool: True if config is valid

    Raises:
        ValueError: If configuration is invalid or API keys missing
    """
    config = load_config()

    # Check required fields
    required_fields = ["hotkey", "asr_provider", "asr_model", "llm_provider", "llm_model"]
    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing required field in config: {field}")

    # Validate API keys
    try:
        get_api_key(config["asr_provider"])
        get_api_key(config["llm_provider"])
    except ValueError as e:
        raise ValueError(f"API key validation failed: {e}")

    return True
