from PyQt6.QtCore import QPoint, QRect
from PyQt6.QtGui import QColor

from drawing_tools import PenStroke, RectangleAction, MarkerStroke, TextAction, LineAction, ArrowAction

def test_pen_stroke() -> None:
    stroke = PenStroke(color=QColor(255, 0, 0), thickness=3)
    assert len(stroke.points) == 0
    stroke.add_point(QPoint(10, 10))
    stroke.add_point(QPoint(20, 20))
    assert len(stroke.points) == 2

def test_rectangle_action() -> None:
    rect = QRect(10, 10, 50, 50)
    action = RectangleAction(color=QColor(0, 255, 0), thickness=2, rect=rect)
    assert action.rect.width() == 50
    assert action.rect.height() == 50

def test_marker_stroke() -> None:
    stroke = MarkerStroke(color=QColor(255, 255, 0), thickness=15)
    stroke.add_point(QPoint(5, 5))
    assert len(stroke.points) == 1

def test_text_action() -> None:
    action = TextAction(color=QColor(0, 0, 0), point=QPoint(100, 100), text="Hello")
    assert action.text == "Hello"
    assert action.point.x() == 100

def test_line_action() -> None:
    action = LineAction(color=QColor(0, 0, 255), thickness=2, start=QPoint(0, 0), end=QPoint(100, 100))
    assert action.start.x() == 0
    assert action.end.x() == 100

def test_arrow_action() -> None:
    action = ArrowAction(color=QColor(255, 0, 255), thickness=3, start=QPoint(50, 50), end=QPoint(150, 150))
    assert action.start.y() == 50
    assert action.end.y() == 150
