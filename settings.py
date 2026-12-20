import json
from pathlib import Path


# Application data directory
APP_DIR = Path.home() / "Library" / "Application Support" / "Mimidoro"
SETTINGS_FILE = APP_DIR / "settings.json"


DEFAULT_SETTINGS = {
    "work_minutes": 25,
    "short_break_minutes": 5,
    "long_break_minutes": 15,
    "long_break_interval": 4,
    "appearance": "Light",
    "language": "en"
}


def validate_settings(data):
    """Validate settings and replace invalid values with defaults."""

    settings = DEFAULT_SETTINGS.copy()

    if not isinstance(data, dict):
        return settings

    for key in (
        "work_minutes",
        "short_break_minutes",
        "long_break_minutes",
        "long_break_interval"
    ):
        value = data.get(key)

        if type(value) is int and 1 <= value <= 999:
            settings[key] = value

    if data.get("appearance") in ("Light", "Dark"):
        settings["appearance"] = data["appearance"]

    if data.get("language") in ("en", "vi"):
        settings["language"] = data["language"]

    return settings


def load_settings():
    """Load saved settings."""

    if not SETTINGS_FILE.exists():
        return DEFAULT_SETTINGS.copy()

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return validate_settings(data)

    except (OSError, ValueError, TypeError):
        return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    """Save application settings."""

    APP_DIR.mkdir(parents=True, exist_ok=True)

    validated = validate_settings(settings)

    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            validated,
            file,
            indent=4,
            ensure_ascii=False
        )