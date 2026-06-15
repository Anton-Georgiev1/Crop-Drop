import json
from pathlib import Path
from typing import Any

from pydantic import ConfigDict, Field
from pydantic_settings import BaseSettings

__all__ = ["AppSettings", "get_settings"]

# Determine a reasonable default path (e.g., ~/Pictures/CropDrop)
DEFAULT_SAVE_DIR = Path.home() / "Pictures" / "CropDrop"
CONFIG_FILE = Path.home() / ".cropdrop_config.json"


class AppSettings(BaseSettings):
    """
    Application settings for Crop Drop.
    Uses Pydantic for validation and defaults.
    """

    model_config = ConfigDict(strict=True)

    default_save_dir: str = Field(
        default=str(DEFAULT_SAVE_DIR),
        description="The default directory where screenshots are saved.",
    )

    screenshot_shortcut: str = Field(
        default="print screen",
        description="The global hotkey to trigger a screenshot.",
    )

    start_with_windows: bool = Field(
        default=False,
        description="Whether the application should start automatically when Windows starts.",
    )

    def save(self, filepath: Path = CONFIG_FILE) -> None:
        """Saves the current configuration to a JSON file."""
        data = self.model_dump()
        filepath.write_text(json.dumps(data, indent=4), encoding="utf-8")

    @classmethod
    def load(cls, filepath: Path = CONFIG_FILE) -> "AppSettings":
        """Loads configuration from a JSON file, or returns defaults if not found."""
        if not filepath.exists():
            return cls()

        try:
            data: dict[str, Any] = json.loads(filepath.read_text(encoding="utf-8"))
            return cls(**data)
        except (json.JSONDecodeError, ValueError):
            # If the config file is corrupted, return defaults
            return cls()


# Singleton instance for the application
_settings: AppSettings | None = None


def get_settings() -> AppSettings:
    """Returns the singleton settings instance, loading it if necessary."""
    global _settings
    if _settings is None:
        _settings = AppSettings.load()
    return _settings
