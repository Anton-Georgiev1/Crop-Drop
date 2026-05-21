import datetime
from pathlib import Path
from typing import cast, Any

from PyQt6.QtCore import Qt, QRect, QPoint, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QPixmap, QMouseEvent, QKeyEvent, QBrush, QImage
from PyQt6.QtWidgets import (
    QWidget,
    QApplication,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QInputDialog,
    QFileDialog,
    QMessageBox,
)

from config import get_settings
from drawing_tools import (
    ToolMode,
    DrawingAction,
    PenStroke,
    RectangleAction,
    MarkerStroke,
    TextAction,
)

__all__ = ["ScreenshotOverlay"]


class ScreenshotOverlay(QWidget):
    """
    A full-screen, frameless overlay that captures the screen and allows the user
    to select an area, annotate it, and save the result.
    """

    closed = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        screen = QApplication.primaryScreen()
        if screen:
            self.original_pixmap = screen.grabWindow(0)
            self.setGeometry(screen.geometry())
        else:
            self.original_pixmap = QPixmap()

        self.overlay_color = QColor(0, 0, 0, 150)
        self.selection_rect = QRect()
        self.is_selecting = False

        self.current_mode: ToolMode = ToolMode.SELECTION
        self.current_color = QColor(Qt.GlobalColor.red)
        self.pen_thickness = 3
        self.marker_thickness = 15

        self.drawing_actions: list[DrawingAction] = []
        self.current_action: DrawingAction | None = None
        self.is_drawing = False

        self._setup_toolbar()
        self.showFullScreen()

    def _setup_toolbar(self) -> None:
        """Sets up the floating toolbar for drawing tools."""
        self.toolbar = QWidget(self)
        layout = QHBoxLayout(self.toolbar)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        self.toolbar.setStyleSheet(
            "QWidget { background-color: #2b2b2b; border-radius: 5px; }"
            "QPushButton { background-color: #3b3b3b; color: white; border: none; padding: 5px 10px; border-radius: 3px; }"
            "QPushButton:hover { background-color: #4b4b4b; }"
            "QPushButton:checked { background-color: #0078d7; }"
        )

        self.btn_select = self._create_tool_button("Select", ToolMode.SELECTION, layout)
        self.btn_select.setChecked(True)
        self.btn_pen = self._create_tool_button("Pen", ToolMode.PEN, layout)
        self.btn_rect = self._create_tool_button("Rect", ToolMode.RECTANGLE, layout)
        self.btn_marker = self._create_tool_button("Marker", ToolMode.MARKER, layout)
        self.btn_text = self._create_tool_button("Text", ToolMode.TEXT, layout)

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self._save_screenshot)
        layout.addWidget(save_btn)

        exit_btn = QPushButton("Exit")
        exit_btn.clicked.connect(self._close_overlay)
        layout.addWidget(exit_btn)

        self.toolbar.hide()

    def _create_tool_button(self, text: str, mode: ToolMode, layout: QHBoxLayout) -> QPushButton:
        btn = QPushButton(text)
        btn.setCheckable(True)
        btn.clicked.connect(lambda _, m=mode: self.set_mode(m))
        layout.addWidget(btn)
        return btn

    def set_mode(self, mode: ToolMode) -> None:
        """Sets the current tool mode and unchecks other buttons."""
        self.current_mode = mode
        self.btn_select.setChecked(mode == ToolMode.SELECTION)
        self.btn_pen.setChecked(mode == ToolMode.PEN)
        self.btn_rect.setChecked(mode == ToolMode.RECTANGLE)
        self.btn_marker.setChecked(mode == ToolMode.MARKER)
        self.btn_text.setChecked(mode == ToolMode.TEXT)

    def paintEvent(self, event: Any) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw the original screenshot
        painter.drawPixmap(0, 0, self.original_pixmap)

        # Draw the dark overlay
        if self.current_mode == ToolMode.SELECTION and not self.selection_rect.isNull():
            # If we have a selection, draw dark overlay everywhere except the selection
            region = QPainter(self)
            painter.setBrush(QBrush(self.overlay_color))
            painter.setPen(Qt.PenStyle.NoPen)
            
            # Top rect
            painter.drawRect(0, 0, self.width(), self.selection_rect.top())
            # Bottom rect
            painter.drawRect(0, self.selection_rect.bottom() + 1, self.width(), self.height() - self.selection_rect.bottom() - 1)
            # Left rect
            painter.drawRect(0, self.selection_rect.top(), self.selection_rect.left(), self.selection_rect.height())
            # Right rect
            painter.drawRect(self.selection_rect.right() + 1, self.selection_rect.top(), self.width() - self.selection_rect.right() - 1, self.selection_rect.height())
            
            # Draw selection border
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine))
            painter.drawRect(self.selection_rect)

        elif self.selection_rect.isNull():
            # No selection yet, dim the whole screen
            painter.setBrush(QBrush(self.overlay_color))
            painter.drawRect(self.rect())
        else:
            # We have a selection but we are not in selection mode
            # Keep dimming outside
            painter.setBrush(QBrush(self.overlay_color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRect(0, 0, self.width(), self.selection_rect.top())
            painter.drawRect(0, self.selection_rect.bottom() + 1, self.width(), self.height() - self.selection_rect.bottom() - 1)
            painter.drawRect(0, self.selection_rect.top(), self.selection_rect.left(), self.selection_rect.height())
            painter.drawRect(self.selection_rect.right() + 1, self.selection_rect.top(), self.width() - self.selection_rect.right() - 1, self.selection_rect.height())

        # Clip drawing to selection area if it exists
        if not self.selection_rect.isNull():
            painter.setClipRect(self.selection_rect)

        # Draw all actions
        for action in self.drawing_actions:
            action.draw(painter)

        # Draw current action
        if self.current_action:
            self.current_action.draw(painter)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return

        if self.current_mode == ToolMode.SELECTION:
            self.is_selecting = True
            self.selection_rect.setTopLeft(event.pos())
            self.selection_rect.setBottomRight(event.pos())
            self.toolbar.hide()
        elif not self.selection_rect.isNull() and self.selection_rect.contains(event.pos()):
            self.is_drawing = True
            if self.current_mode == ToolMode.PEN:
                stroke = PenStroke(color=self.current_color, thickness=self.pen_thickness)
                stroke.add_point(event.pos())
                self.current_action = stroke
            elif self.current_mode == ToolMode.MARKER:
                stroke = MarkerStroke(color=self.current_color, thickness=self.marker_thickness)
                stroke.add_point(event.pos())
                self.current_action = stroke
            elif self.current_mode == ToolMode.RECTANGLE:
                rect = QRect(event.pos(), event.pos())
                self.current_action = RectangleAction(color=self.current_color, thickness=self.pen_thickness, rect=rect)
            elif self.current_mode == ToolMode.TEXT:
                text, ok = QInputDialog.getText(self, "Text Input", "Enter text:")
                if ok and text:
                    action = TextAction(color=self.current_color, point=event.pos(), text=text)
                    self.drawing_actions.append(action)
                self.is_drawing = False

        self.update()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self.is_selecting:
            self.selection_rect.setBottomRight(event.pos())
            self.update()
        elif self.is_drawing and self.current_action:
            if isinstance(self.current_action, (PenStroke, MarkerStroke)):
                self.current_action.add_point(event.pos())
            elif isinstance(self.current_action, RectangleAction):
                self.current_action.rect.setBottomRight(event.pos())
            self.update()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return

        if self.is_selecting:
            self.is_selecting = False
            self.selection_rect = self.selection_rect.normalized()
            if self.selection_rect.width() > 10 and self.selection_rect.height() > 10:
                self._update_toolbar_position()
                self.toolbar.show()
                # Switch to Pen mode automatically after selection for convenience
                self.set_mode(ToolMode.PEN)
            else:
                self.selection_rect = QRect()
        elif self.is_drawing:
            self.is_drawing = False
            if self.current_action:
                self.drawing_actions.append(self.current_action)
                self.current_action = None

        self.update()

    def _update_toolbar_position(self) -> None:
        """Positions the toolbar near the bottom-right of the selection."""
        if self.selection_rect.isNull():
            return
        
        self.toolbar.adjustSize()
        tb_width = self.toolbar.width()
        tb_height = self.toolbar.height()

        # Try bottom right
        x = self.selection_rect.right() - tb_width
        y = self.selection_rect.bottom() + 5

        if y + tb_height > self.height():
            y = self.selection_rect.top() - tb_height - 5
        if x < 0:
            x = 0

        self.toolbar.move(x, y)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self._close_overlay()
        elif event.key() == Qt.Key.Key_Z and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            # Simple Undo
            if self.drawing_actions:
                self.drawing_actions.pop()
                self.update()

    def _save_screenshot(self) -> None:
        if self.selection_rect.isNull():
            return

        self.toolbar.hide()
        
        # We need to grab only the selected region
        # First, draw everything onto a new pixmap
        result_pixmap = QPixmap(self.original_pixmap.size())
        painter = QPainter(result_pixmap)
        painter.drawPixmap(0, 0, self.original_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        for action in self.drawing_actions:
            action.draw(painter)
            
        painter.end()

        # Crop to selection
        cropped = result_pixmap.copy(self.selection_rect)

        settings = get_settings()
        default_dir = Path(settings.default_save_dir)
        default_dir.mkdir(parents=True, exist_ok=True)
        
        filename = f"Screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        default_path = default_dir / filename

        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Screenshot",
            str(default_path),
            "Images (*.png *.jpg)",
        )

        if save_path:
            cropped.save(save_path)
            # Update default dir if user changed it
            new_dir = Path(save_path).parent
            if new_dir != default_dir:
                settings.default_save_dir = str(new_dir)
                settings.save()
            self._close_overlay()
        else:
            self.toolbar.show()

    def _close_overlay(self) -> None:
        self.closed.emit()
        self.close()
