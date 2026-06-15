import enum
from dataclasses import dataclass, field
from typing import Protocol

from PyQt6.QtCore import QPoint, QRect, Qt
from PyQt6.QtGui import QColor, QPainter, QPen


class ToolMode(enum.Enum):
    """Available modes for the screen capture overlay."""

    SELECTION = enum.auto()
    PEN = enum.auto()
    RECTANGLE = enum.auto()
    MARKER = enum.auto()
    TEXT = enum.auto()
    LINE = enum.auto()
    ARROW = enum.auto()
    MOVE = enum.auto()


class DrawingAction(Protocol):
    """Protocol for all drawing actions to allow polymorphic rendering."""

    def draw(self, painter: QPainter) -> None:
        """Render the action using the provided QPainter."""
        ...


@dataclass
class PenStroke:
    """A freehand pen stroke."""

    color: QColor
    thickness: int
    points: list[QPoint] = field(default_factory=list)

    def add_point(self, point: QPoint) -> None:
        self.points.append(point)

    def draw(self, painter: QPainter) -> None:
        if len(self.points) < 2:
            return
        pen = QPen(self.color, self.thickness)
        painter.setPen(pen)
        for i in range(len(self.points) - 1):
            painter.drawLine(self.points[i], self.points[i + 1])


@dataclass
class RectangleAction:
    """A drawn rectangle."""

    color: QColor
    thickness: int
    rect: QRect

    def draw(self, painter: QPainter) -> None:
        if self.rect.isNull():
            return
        pen = QPen(self.color, self.thickness)
        painter.setPen(pen)
        painter.drawRect(self.rect)


@dataclass
class LineAction:
    """A straight line."""

    color: QColor
    thickness: int
    start: QPoint
    end: QPoint

    def draw(self, painter: QPainter) -> None:
        if self.start == self.end:
            return
        pen = QPen(self.color, self.thickness)
        painter.setPen(pen)
        painter.drawLine(self.start, self.end)


@dataclass
class ArrowAction:
    """An arrow pointing from start to end."""

    color: QColor
    thickness: int
    start: QPoint
    end: QPoint

    def draw(self, painter: QPainter) -> None:
        if self.start == self.end:
            return
        pen = QPen(self.color, self.thickness)
        painter.setPen(pen)
        painter.drawLine(self.start, self.end)

        # Draw arrow head
        import math
        
        angle = math.atan2(self.end.y() - self.start.y(), self.end.x() - self.start.x())
        head_length = self.thickness * 4
        head_angle = math.pi / 6  # 30 degrees

        head1 = QPoint(
            int(self.end.x() - head_length * math.cos(angle - head_angle)),
            int(self.end.y() - head_length * math.sin(angle - head_angle))
        )
        head2 = QPoint(
            int(self.end.x() - head_length * math.cos(angle + head_angle)),
            int(self.end.y() - head_length * math.sin(angle + head_angle))
        )

        painter.drawLine(self.end, head1)
        painter.drawLine(self.end, head2)


@dataclass
class MarkerStroke:
    """A highlighter/marker stroke (semi-transparent)."""

    color: QColor
    thickness: int
    points: list[QPoint] = field(default_factory=list)

    def add_point(self, point: QPoint) -> None:
        self.points.append(point)

    def draw(self, painter: QPainter) -> None:
        if len(self.points) < 2:
            return
        marker_color = QColor(self.color)
        marker_color.setAlpha(100)  # Semi-transparent
        pen = QPen(marker_color, self.thickness)
        painter.setPen(pen)
        for i in range(len(self.points) - 1):
            painter.drawLine(self.points[i], self.points[i + 1])


@dataclass
class TextAction:
    """A text label drawn on the screen."""

    color: QColor
    point: QPoint
    text: str
    font_size: int = 16
    _bounding_rect: QRect = field(default_factory=QRect)

    def draw(self, painter: QPainter) -> None:
        if not self.text:
            return
        font = painter.font()
        font.setPointSize(self.font_size)
        painter.setFont(font)
        
        pen = QPen(self.color)
        painter.setPen(pen)
        
        # Calculate bounding rect for hit testing
        metrics = painter.fontMetrics()
        rect = metrics.boundingRect(self.text)
        # Translate to the draw point
        rect.translate(self.point.x(), self.point.y() - metrics.ascent())
        self._bounding_rect = rect
        
        painter.drawText(self.point, self.text)
        
    def contains(self, pos: QPoint) -> bool:
        """Returns True if the point is inside the text's bounding box."""
        # Add a little padding to the bounding rect for easier clicking
        hit_rect = self._bounding_rect.adjusted(-5, -5, 5, 5)
        return hit_rect.contains(pos)
