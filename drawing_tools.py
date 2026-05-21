import enum
from dataclasses import dataclass, field
from typing import Protocol

from PyQt6.QtCore import QPoint, QRect
from PyQt6.QtGui import QColor, QPainter, QPen


class ToolMode(enum.Enum):
    """Available modes for the screen capture overlay."""

    SELECTION = enum.auto()
    PEN = enum.auto()
    RECTANGLE = enum.auto()
    MARKER = enum.auto()
    TEXT = enum.auto()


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

    def draw(self, painter: QPainter) -> None:
        if not self.text:
            return
        pen = QPen(self.color)
        painter.setPen(pen)
        painter.drawText(self.point, self.text)
