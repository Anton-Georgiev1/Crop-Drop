import datetime
from pathlib import Path
from typing import Any

from PyQt6.QtCore import Qt, QRect, QPoint, pyqtSignal, QTimer
from PyQt6.QtGui import (
    QPainter,
    QColor,
    QPen,
    QPixmap,
    QMouseEvent,
    QKeyEvent,
    QBrush,
    QImage,
    QRegion,
    QFontMetrics,
    QFont,
    QPaintEvent,
)
from PyQt6.QtWidgets import (
    QWidget,
    QApplication,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QMessageBox,
    QColorDialog,
    QComboBox,
    QLineEdit,
)

from config import get_settings
from drawing_tools import (
    ToolMode,
    DrawingAction,
    PenStroke,
    RectangleAction,
    LineAction,
    ArrowAction,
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
        self.text_size = 16

        self.drawing_actions: list[DrawingAction] = []
        self.current_action: DrawingAction | None = None
        self.is_drawing = False

        # Text moving logic
        self.dragged_text: TextAction | None = None
        self.drag_offset: QPoint = QPoint()
        self.moving_text: TextAction | None = None
        self.move_select_rect: QRect = QRect()

        # Inline text editor
        self.text_editor = QLineEdit(self)
        self.text_editor.hide()
        self.text_editor.setFrame(False)
        self.text_editor.setStyleSheet("background: transparent; color: transparent;") # Real color painted below
        self.text_editor.editingFinished.connect(self._commit_text)
        self.text_editor_pos = QPoint()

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

        self.btn_select = self._create_tool_button("🖱️ Select", ToolMode.SELECTION, layout)
        self.btn_select.setChecked(True)
        self.btn_pen = self._create_tool_button("🖊️ Pen", ToolMode.PEN, layout)
        self.btn_line = self._create_tool_button("📏 Line", ToolMode.LINE, layout)
        self.btn_arrow = self._create_tool_button("↗️ Arrow", ToolMode.ARROW, layout)
        self.btn_rect = self._create_tool_button("⬜ Rect", ToolMode.RECTANGLE, layout)
        self.btn_marker = self._create_tool_button("🖍️ Marker", ToolMode.MARKER, layout)
        self.btn_text = self._create_tool_button("🔤 Text", ToolMode.TEXT, layout)
        
        # Text size picker next to Text tool
        self.combo_size = QComboBox()
        self.combo_size.addItems(["12", "14", "16", "20", "24", "32", "48", "64"])
        self.combo_size.setCurrentText(str(self.text_size))
        self.combo_size.currentTextChanged.connect(self._change_text_size)
        self.combo_size.setStyleSheet(
            "QComboBox { background-color: #3b3b3b; color: white; border: 1px solid #555; padding: 2px; border-radius: 3px; min-width: 50px; }"
            "QComboBox:hover { background-color: #4b4b4b; }"
            "QComboBox QAbstractItemView { background-color: #2b2b2b; color: white; selection-background-color: #0078d7; }"
        )
        layout.addWidget(self.combo_size)

        self.btn_move = self._create_tool_button("✥ Move", ToolMode.MOVE, layout)

        # Color picker
        self.btn_color = QPushButton()
        self.btn_color.setFixedSize(24, 24)
        self._update_color_btn()
        self.btn_color.clicked.connect(self._pick_color)
        layout.addWidget(self.btn_color)

        copy_btn = QPushButton("📋 Copy")
        copy_btn.clicked.connect(self._copy_screenshot)
        layout.addWidget(copy_btn)

        save_btn = QPushButton("💾 Save")
        save_btn.clicked.connect(self._save_screenshot)
        layout.addWidget(save_btn)

        exit_btn = QPushButton("🚪 Exit")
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
        self._commit_text() # Commit any pending text before switching
        self.current_mode = mode
        self.moving_text = None
        self.move_select_rect = QRect()
        self.btn_select.setChecked(mode == ToolMode.SELECTION)
        self.btn_pen.setChecked(mode == ToolMode.PEN)
        self.btn_line.setChecked(mode == ToolMode.LINE)
        self.btn_arrow.setChecked(mode == ToolMode.ARROW)
        self.btn_rect.setChecked(mode == ToolMode.RECTANGLE)
        self.btn_marker.setChecked(mode == ToolMode.MARKER)
        self.btn_text.setChecked(mode == ToolMode.TEXT)
        self.btn_move.setChecked(mode == ToolMode.MOVE)
        
        self.combo_size.setVisible(mode == ToolMode.TEXT)

    def _update_color_btn(self) -> None:
        self.btn_color.setStyleSheet(f"background-color: {self.current_color.name()}; border: 1px solid white;")
        
    def _pick_color(self) -> None:
        color = QColorDialog.getColor(self.current_color, self, "Pick Color")
        if color.isValid():
            self.current_color = color
            self._update_color_btn()
            
            # If a text action is being edited or was just dragged, update its color
            if self.dragged_text:
                self.dragged_text.color = self.current_color
                self.update()
            
    def _change_text_size(self, size_str: str) -> None:
        try:
            self.text_size = int(size_str)
            if self.dragged_text:
                self.dragged_text.font_size = self.text_size
                self.update()
        except ValueError:
            pass

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw the original screenshot
        painter.drawPixmap(0, 0, self.original_pixmap)

        normalized_rect = self.selection_rect.normalized()

        # Draw the dark overlay
        if self.current_mode == ToolMode.SELECTION and not normalized_rect.isNull():
            # Create a region for the whole screen
            dark_region = QRegion(self.rect())
            # Subtract the selection region
            dark_region = dark_region.subtracted(QRegion(normalized_rect))
            
            painter.setClipRegion(dark_region)
            painter.fillRect(self.rect(), self.overlay_color)
            
            # Reset clipping to draw the border
            painter.setClipping(False)

        elif normalized_rect.isNull():
            # No selection yet, dim the whole screen
            painter.fillRect(self.rect(), self.overlay_color)
        else:
            # We have a selection but we are not in selection mode
            # Dim outside
            dark_region = QRegion(self.rect()).subtracted(QRegion(normalized_rect))
            painter.setClipRegion(dark_region)
            painter.fillRect(self.rect(), self.overlay_color)
            painter.setClipping(False)

        # Always draw the selection border if there is a selection
        if not normalized_rect.isNull():
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(Qt.GlobalColor.white, 2, Qt.PenStyle.DashLine))
            painter.drawRect(normalized_rect)

        # Clip drawing to selection area if it exists
        if not normalized_rect.isNull():
            painter.setClipRect(normalized_rect)

        # Draw all actions
        for action in self.drawing_actions:
            action.draw(painter)

        # Draw Move mode helpers
        if self.current_mode == ToolMode.MOVE:
            # 1. Draw the box being dragged to select text
            if not self.move_select_rect.isNull():
                painter.setPen(QPen(Qt.GlobalColor.cyan, 1, Qt.PenStyle.DashLine))
                painter.setBrush(QColor(0, 255, 255, 30))
                painter.drawRect(self.move_select_rect.normalized())

            # 2. Draw the currently selected text highlight and jump-ghost
            if self.moving_text:
                # Highlight original position
                painter.setPen(QPen(Qt.GlobalColor.white, 1, Qt.PenStyle.DashLine))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(self.moving_text._bounding_rect.adjusted(-2, -2, 2, 2))

                # Ghost at mouse position (optional, but helpful for "point and click")
                # We'll just show the highlight at the target position in mouseMove if we want,
                # but for now let's just highlight the selection.

        # Draw current action
        if self.current_action:
            self.current_action.draw(painter)

        # Draw text editor fake text
        if self.text_editor.isVisible():
            font = painter.font()
            font.setPointSize(self.text_size)
            painter.setFont(font)
            painter.setPen(QPen(self.current_color))
            painter.drawText(self.text_editor_pos, self.text_editor.text() + "|")

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return

        self._commit_text()
        
        # Dedicated MOVE mode: Box select then jump
        if self.current_mode == ToolMode.MOVE:
            if self.moving_text:
                # We have a text selected, so this click moves it to the cursor
                # Center the text or use the original offset? User said "at this position".
                # Let's use the click point as the new text origin (base line start)
                self.moving_text.point = event.pos()
                self.moving_text = None
                self.update()
                return
            else:
                # Start drawing a selection box to grab a text
                self.is_drawing = True
                self.move_select_rect = QRect(event.pos(), event.pos())
                self.update()
                return

        if self.current_mode == ToolMode.SELECTION:
            # Check if we're clicking an existing text to move it (Drag mode)
            for action in reversed(self.drawing_actions):
                if isinstance(action, TextAction) and action.contains(event.pos()):
                    self.dragged_text = action
                    self.drag_offset = action.point - event.pos()
                    self.drawing_actions.remove(action)
                    self.drawing_actions.append(action)
                    self.update()
                    return

            self.is_selecting = True
            self.selection_rect.setTopLeft(event.pos())
            self.selection_rect.setBottomRight(event.pos())
            self.toolbar.hide()
        elif not self.selection_rect.isNull() and self.selection_rect.normalized().contains(event.pos()):
            # Hit test for text in ANY mode within the selection
            for action in reversed(self.drawing_actions):
                if isinstance(action, TextAction) and action.contains(event.pos()):
                    self.dragged_text = action
                    self.drag_offset = action.point - event.pos()
                    self.drawing_actions.remove(action)
                    self.drawing_actions.append(action)
                    self.update()
                    return

            self.is_drawing = True
            self.dragged_text = None
            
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
            elif self.current_mode == ToolMode.LINE:
                self.current_action = LineAction(color=self.current_color, thickness=self.pen_thickness, start=event.pos(), end=event.pos())
            elif self.current_mode == ToolMode.ARROW:
                self.current_action = ArrowAction(color=self.current_color, thickness=self.pen_thickness, start=event.pos(), end=event.pos())
            elif self.current_mode == ToolMode.TEXT:
                self._start_text_editor(event.pos())

        self.update()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self.is_selecting:
            self.selection_rect.setBottomRight(event.pos())
            self.update()
        elif self.current_mode == ToolMode.MOVE and self.is_drawing:
            self.move_select_rect.setBottomRight(event.pos())
            self.update()
        elif self.dragged_text:
            self.dragged_text.point = event.pos() + self.drag_offset
            self.update()
        elif self.is_drawing and self.current_action:
            if isinstance(self.current_action, (PenStroke, MarkerStroke)):
                self.current_action.add_point(event.pos())
            elif isinstance(self.current_action, RectangleAction):
                self.current_action.rect.setBottomRight(event.pos())
            elif isinstance(self.current_action, (LineAction, ArrowAction)):
                self.current_action.end = event.pos()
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
                self.set_mode(ToolMode.PEN)
            else:
                self.selection_rect = QRect()
        elif self.current_mode == ToolMode.MOVE and self.is_drawing:
            self.is_drawing = False
            norm_rect = self.move_select_rect.normalized()
            # Find the text action inside this selection box
            for action in reversed(self.drawing_actions):
                if isinstance(action, TextAction):
                    # Check if the text's bounding rect intersects our selection box
                    if action._bounding_rect.intersects(norm_rect) or norm_rect.contains(action.point):
                        self.moving_text = action
                        # Move to top of drawing order
                        self.drawing_actions.remove(action)
                        self.drawing_actions.append(action)
                        break
            self.move_select_rect = QRect()
        elif self.dragged_text:
            self.dragged_text = None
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

    def _start_text_editor(self, pos: QPoint) -> None:
        """Starts the inline text editor."""
        self.text_editor_pos = pos
        font = QFont()
        font.setPointSize(self.text_size)
        metrics = QFontMetrics(font)
        
        # Position the line edit so text aligns with the click
        self.text_editor.setFont(font)
        self.text_editor.setGeometry(pos.x(), pos.y() - metrics.ascent(), 500, metrics.height() + 10)
        self.text_editor.setText("")
        self.text_editor.show()
        self.text_editor.setFocus()
        
        # We repaint text manually in paintEvent so it looks seamless
        self.text_editor.textChanged.connect(lambda: self.update())

    def _commit_text(self) -> None:
        if self.text_editor.isVisible():
            text = self.text_editor.text()
            if text:
                action = TextAction(color=self.current_color, point=self.text_editor_pos, text=text, font_size=self.text_size)
                self.drawing_actions.append(action)
            self.text_editor.hide()
            self.text_editor.setText("")
            self.text_editor.textChanged.disconnect()
            self.update()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if self.text_editor.isVisible():
            if event.key() == Qt.Key.Key_Escape:
                self.text_editor.hide()
                self.text_editor.setText("")
                self.update()
            return

        if event.key() == Qt.Key.Key_Escape:
            self._close_overlay()
        elif event.key() == Qt.Key.Key_Delete and self.dragged_text:
            # Optionally allow deleting text if hovered/selected and Delete is pressed
            pass
        elif event.key() == Qt.Key.Key_Z and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            # Simple Undo
            if self.drawing_actions:
                self.drawing_actions.pop()
                self.update()
        elif event.key() == Qt.Key.Key_C and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self._copy_screenshot()
        elif event.key() == Qt.Key.Key_S and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self._save_screenshot()

    def _get_cropped_pixmap(self) -> QPixmap | None:
        """Helper to get the final cropped image with annotations."""
        normalized_rect = self.selection_rect.normalized()
        if normalized_rect.isNull():
            return None

        result_pixmap = QPixmap(self.original_pixmap.size())
        painter = QPainter(result_pixmap)
        painter.drawPixmap(0, 0, self.original_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        for action in self.drawing_actions:
            action.draw(painter)
            
        painter.end()

        return result_pixmap.copy(normalized_rect)

    def _copy_screenshot(self) -> None:
        cropped = self._get_cropped_pixmap()
        if cropped:
            self.toolbar.hide()
            QApplication.clipboard().setPixmap(cropped) # type: ignore
            self._close_overlay()

    def _save_screenshot(self) -> None:
        cropped = self._get_cropped_pixmap()
        if not cropped:
            return

        self.toolbar.hide()

        settings = get_settings()
        default_dir = Path(settings.default_save_dir)
        default_dir.mkdir(parents=True, exist_ok=True)
        
        filename = f"Screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        default_path = default_dir / filename

        cropped.save(str(default_path))
        
        self._close_overlay()

    def _close_overlay(self) -> None:
        self.closed.emit()
        self.close()
