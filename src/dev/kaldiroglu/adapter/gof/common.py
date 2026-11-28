"""What the drawing editor works with: points, bounding boxes, the `Shape` protocol, its
manipulators, a line, and the `TextView` that does not fit.

GoF's `Shape.BoundingBox` returns its two corners through two reference arguments. Here
`bounding_box()` returns one frozen `BoundingBox` instead.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class Point:
    """A point in the drawing."""

    x: float
    y: float

    def __str__(self) -> str:
        return f"({self.x:.1f}, {self.y:.1f})"


@dataclass(frozen=True)
class BoundingBox:
    """The rectangle `Shape.bounding_box()` returns, by two opposite corners."""

    bottom_left: Point
    top_right: Point

    def __str__(self) -> str:
        return f"BoundingBox[{self.bottom_left} -> {self.top_right}]"


@runtime_checkable
class Manipulator(Protocol):
    """Moves a shape on the screen when the user drags it (GoF, p. 140)."""

    def manipulate(self) -> None: ...


@runtime_checkable
class Shape(Protocol):
    """The Target: what the drawing editor knows how to use. Every graphic in the editor,
    a line, a polygon or a text, is used through these three operations."""

    def bounding_box(self) -> BoundingBox:
        """The smallest rectangle around the shape."""
        ...

    def create_manipulator(self) -> Manipulator:
        """A manipulator that moves this shape. A factory method."""
        ...

    def is_empty(self) -> bool:
        """True if the shape has nothing to show."""
        ...


@dataclass(frozen=True)
class TextManipulator:
    """The manipulator a text shape creates (GoF, p. 147)."""

    owner: Shape

    def manipulate(self) -> None:
        print(f"    [TextManipulator] manipulating {self.owner}")


@dataclass(frozen=True)
class LineManipulator:
    """The manipulator a `LineShape` creates."""

    owner: Shape

    def manipulate(self) -> None:
        print(f"    [LineManipulator] manipulating {self.owner}")


@dataclass(frozen=True)
class LineShape:
    """A shape that needs no adapter. A line, given by its two end points."""

    start: Point
    end: Point

    def bounding_box(self) -> BoundingBox:
        return BoundingBox(Point(min(self.start.x, self.end.x), min(self.start.y, self.end.y)),
                           Point(max(self.start.x, self.end.x), max(self.start.y, self.end.y)))

    def create_manipulator(self) -> Manipulator:
        return LineManipulator(self)

    def is_empty(self) -> bool:
        return False

    def __str__(self) -> str:
        return f"LineShape {self.start}-{self.end}"


class TextView:
    """The Adaptee: a class that already displays and edits text.

    It is good code, and it does not change. Its operations do not match `Shape`: it has
    `get_origin` and `get_extent`, not `bounding_box` and `create_manipulator`. These are
    GoF's names for the adaptee (`GetOrigin`, `GetExtent`), kept because they are the
    interface that does not fit.
    """

    def __init__(self, origin: Point, width: float, height: float, text: str) -> None:
        self._origin = origin
        self._width = width
        self._height = height
        self._text = text

    def get_origin(self) -> Point:
        """The bottom left corner of the text."""
        return self._origin

    def get_extent(self) -> Point:
        """The size of the text, as a (width, height) pair."""
        return Point(self._width, self._height)

    def is_empty(self) -> bool:
        return not self._text

    def __str__(self) -> str:
        return f'TextView["{self._text}"]'
