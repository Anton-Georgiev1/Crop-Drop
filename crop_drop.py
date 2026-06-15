import sys
import keyboard
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon

from config import get_settings
from tray_icon import AppTrayIcon
from startup_manager import set_startup

def main() -> None:
    """Main entry point for Crop Drop."""
    app = QApplication(sys.argv)
    
    settings = get_settings()
    
    # Sync startup registry key with settings
    set_startup(settings.start_with_windows)

    # Crucial for a system tray application: don't exit when the overlay is closed
    app.setQuitOnLastWindowClosed(False)

    # Optional: set a default app icon
    app.setWindowIcon(QIcon.fromTheme("camera-photo"))

    tray_icon = AppTrayIcon()
    tray_icon.show()

    # Register the global hotkey
    settings = get_settings()
    try:
        # We emit the signal which is thread-safe to call from the keyboard hook thread
        keyboard.add_hotkey(settings.screenshot_shortcut, tray_icon.hotkey_triggered.emit)
    except ValueError as e:
        print(f"Failed to register hotkey: {e}")

    # Inform the user that the app is running in the background
    tray_icon.showMessage(
        "Crop Drop Started",
        f"Running in the background.\nPress '{settings.screenshot_shortcut}' or click tray icon.",
        QIcon.fromTheme("camera-photo"),
        3000,
    )

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
