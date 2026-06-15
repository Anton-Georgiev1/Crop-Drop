import sys
import winreg
from pathlib import Path

def set_startup(enabled: bool) -> None:
    """
    Enables or disables the application to start with Windows.
    Uses the Windows Registry (HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run).
    """
    app_name = "CropDrop"
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    
    # Get the path to the current executable or script
    if getattr(sys, 'frozen', False):
        # If running as a bundled executable
        app_path = sys.executable
    else:
        # If running as a script
        app_path = f'"{sys.executable}" "{Path(__file__).parent / "crop_drop.py"}"'

    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
        if enabled:
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, app_path)
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except FileNotFoundError:
                # Key already doesn't exist
                pass
        winreg.CloseKey(key)
    except Exception as e:
        print(f"Error managing startup registry: {e}")

def is_startup_enabled() -> bool:
    """Checks if the application is set to start with Windows."""
    app_name = "CropDrop"
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ)
        try:
            winreg.QueryValueEx(key, app_name)
            enabled = True
        except FileNotFoundError:
            enabled = False
        winreg.CloseKey(key)
        return enabled
    except Exception:
        return False
