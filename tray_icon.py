from pathlib import Path
import os
import subprocess
import sys

from PyQt6.QtWidgets import (
    QSystemTrayIcon,
    QMenu,
    QApplication,
    QFileDialog,
    QInputDialog,
)
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import QObject, pyqtSignal

from config import get_settings
from screenshot_overlay import ScreenshotOverlay
from startup_manager import set_startup

__all__ = ["AppTrayIcon"]


class AppTrayIcon(QSystemTrayIcon):
    """
    System tray icon for Crop Drop, providing background execution
    and access to main features.
    """
    
    hotkey_triggered = pyqtSignal()

    def __init__(self, parent: QObject | None = None) -> None:
        # Create a simple icon programmatically if none provided, 
        # but normally you'd load a PNG/ICO here.
        # For this tool, we'll use a fallback empty/default icon
        icon = QIcon.fromTheme("camera-photo", QIcon("icon.png"))
        super().__init__(icon, parent)
        
        self.setToolTip("Crop Drop - Screen Capture")
        self.overlay: ScreenshotOverlay | None = None

        self._setup_menu()
        self.hotkey_triggered.connect(self.take_screenshot)

    def _setup_menu(self) -> None:
        self.menu = QMenu()

        self.action_capture = QAction("📸 Take Screenshot", self)
        self.action_capture.triggered.connect(self.take_screenshot)
        self.menu.addAction(self.action_capture)

        self.menu.addSeparator()

        self.action_open_folder = QAction("📁 Open Default Folder", self)
        self.action_open_folder.triggered.connect(self.open_default_folder)
        self.menu.addAction(self.action_open_folder)

        self.action_change_folder = QAction("⚙️ Change Default Folder...", self)
        self.action_change_folder.triggered.connect(self.change_default_folder)
        self.menu.addAction(self.action_change_folder)

        self.action_change_shortcut = QAction("⌨️ Change Shortcut...", self)
        self.action_change_shortcut.triggered.connect(self.change_shortcut)
        self.menu.addAction(self.action_change_shortcut)

        self.action_startup = QAction("🚀 Start with Windows", self)
        self.action_startup.setCheckable(True)
        settings = get_settings()
        self.action_startup.setChecked(settings.start_with_windows)
        self.action_startup.triggered.connect(self.toggle_startup)
        self.menu.addAction(self.action_startup)

        self.menu.addSeparator()

        self.action_quit = QAction("❌ Quit", self)
        self.action_quit.triggered.connect(QApplication.instance().quit) # type: ignore
        self.menu.addAction(self.action_quit)

        self.setContextMenu(self.menu)
        self.activated.connect(self._on_tray_activated)

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.take_screenshot()

    def take_screenshot(self) -> None:
        """Initializes and shows the screenshot overlay."""
        if self.overlay is not None:
            return  # Already capturing

        self.overlay = ScreenshotOverlay()
        self.overlay.closed.connect(self._on_overlay_closed)
        self.overlay.show()

    def _on_overlay_closed(self) -> None:
        """Cleans up the overlay after it's closed."""
        if self.overlay:
            self.overlay.deleteLater()
            self.overlay = None

    def open_default_folder(self) -> None:
        """Opens the default save directory in the file explorer."""
        settings = get_settings()
        folder = Path(settings.default_save_dir)
        folder.mkdir(parents=True, exist_ok=True)
        
        if sys.platform == "win32":
            os.startfile(folder)
        elif sys.platform == "darwin":
            subprocess.run(["open", str(folder)])
        else:
            subprocess.run(["xdg-open", str(folder)])

    def change_default_folder(self) -> None:
        """Prompts the user to select a new default save directory."""
        settings = get_settings()
        new_dir = QFileDialog.getExistingDirectory(
            None, "Select Default Save Directory", settings.default_save_dir
        )
        if new_dir:
            settings.default_save_dir = str(Path(new_dir))
            settings.save()
            self.showMessage(
                "Folder Changed",
                f"Default save folder updated to:\n{new_dir}",
                QSystemTrayIcon.MessageIcon.Information,
                2000,
            )

    def change_shortcut(self) -> None:
        """Prompts the user to change the screenshot shortcut."""
        settings = get_settings()
        new_shortcut, ok = QInputDialog.getText(
            None,
            "Change Shortcut",
            "Enter new shortcut (e.g., 'ctrl+shift+p', 'print screen'):",
            text=settings.screenshot_shortcut
        )
        if ok and new_shortcut:
            settings.screenshot_shortcut = new_shortcut
            settings.save()
            self.showMessage(
                "Shortcut Changed",
                f"Shortcut updated to: {new_shortcut}\nRestart required to apply changes fully.",
                QSystemTrayIcon.MessageIcon.Information,
                3000,
            )

    def toggle_startup(self, checked: bool) -> None:
        """Toggles the start with windows setting."""
        settings = get_settings()
        settings.start_with_windows = checked
        settings.save()
        set_startup(checked)
        
        status = "enabled" if checked else "disabled"
        self.showMessage(
            "Startup Setting",
            f"Start with Windows has been {status}.",
            QSystemTrayIcon.MessageIcon.Information,
            2000,
        )

