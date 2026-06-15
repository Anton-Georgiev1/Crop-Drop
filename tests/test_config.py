import json
from pathlib import Path
from config import AppSettings

def test_app_settings_default(tmp_path: Path) -> None:
    """Test that default settings are loaded correctly."""
    settings = AppSettings()
    assert settings.default_save_dir != ""

def test_app_settings_save_and_load(tmp_path: Path) -> None:
    """Test saving to a JSON file and loading from it."""
    config_file = tmp_path / "config.json"
    
    settings = AppSettings(default_save_dir="/custom/path")
    settings.save(config_file)
    
    assert config_file.exists()
    
    # Load settings from file
    loaded_settings = AppSettings.load(config_file)
    assert loaded_settings.default_save_dir == "/custom/path"

def test_app_settings_start_with_windows(tmp_path: Path) -> None:
    """Test start_with_windows setting."""
    config_file = tmp_path / "config.json"
    settings = AppSettings(start_with_windows=True)
    settings.save(config_file)
    
    loaded_settings = AppSettings.load(config_file)
    assert loaded_settings.start_with_windows is True

def test_app_settings_corrupted_file(tmp_path: Path) -> None:
    """Test that a corrupted JSON file falls back to defaults."""
    config_file = tmp_path / "config.json"
    config_file.write_text("invalid json")
    
    loaded_settings = AppSettings.load(config_file)
    assert loaded_settings.default_save_dir == AppSettings().default_save_dir
