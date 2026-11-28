"""A pluggable shape adapter: one adapter class, two adaptees that have nothing in common.

GoF implementation issue 2 (pluggable adapters), technique (c) (parameterized adapters):
the adapter stores "a block for each individual request". Here a block is a function.
`PluggableShapeAdapter` takes one function for `bounding_box` and one for `is_empty`, the
narrow interface, so a `TextView` and a `Circle` need no adapter class each.

`create_manipulator` is not part of the narrow interface: it is the same for every adaptee.
"""

from collections.abc import Callable

from dev.kaldiroglu.adapter.gof.common import (
    BoundingBox,
    Manipulator,
    Point,
    Shape,
    TextManipulator,
    TextView,
)
from dev.kaldiroglu.adapter.gof.editor import show


class Circle:
    """A second Adaptee. It knows nothing of `Shape`, `TextView` or bounding boxes."""

    def __init__(self, center: Point, radius: float) -> None:
        self._center = center
        self._radius = radius

    @property
    def center(self) -> Point:
        return self._center

    @property
    def radius(self) -> float:
        return self._radius

    def __str__(self) -> str:
        return f"Circle@{self._center} r={float(self._radius)}"


class PluggableShapeAdapter:
    """The Adapter: any object, used as a `Shape`, through two functions."""

    def __init__(self, description: str, bounding_box_fn: Callable[[], BoundingBox],
                 is_empty_fn: Callable[[], bool]) -> None:
        self._description = description
        self._bounding_box_fn = bounding_box_fn
        self._is_empty_fn = is_empty_fn

    def bounding_box(self) -> BoundingBox:
        return self._bounding_box_fn()

    def is_empty(self) -> bool:
        return self._is_empty_fn()

    def create_manipulator(self) -> Manipulator:
        return TextManipulator(self)

    def __str__(self) -> str:
        return self._description


def text_box(text: TextView) -> BoundingBox:
    """The text view's box, from its origin and extent."""
    origin = text.get_origin()
    extent = text.get_extent()
    return BoundingBox(origin, Point(origin.x + extent.x, origin.y + extent.y))


def circle_box(circle: Circle) -> BoundingBox:
    """The circle's box: its center, plus and minus its radius."""
    center, radius = circle.center, circle.radius
    return BoundingBox(Point(center.x - radius, center.y - radius),
                       Point(center.x + radius, center.y + radius))


def two_adaptees() -> None:
    """One pluggable adapter class shows a text view and a circle as shapes."""
    print("== Domain A: drawing editor (one PluggableShapeAdapter, two adaptees) ==")

    text = TextView(Point(10, 10), 100, 20, "Pluggable")
    adapted_text: Shape = PluggableShapeAdapter(f"PluggableShape[{text}]",
                                                lambda: text_box(text), text.is_empty)

    circle = Circle(Point(50, 50), 30)
    adapted_circle: Shape = PluggableShapeAdapter(f"PluggableShape[{circle}]",
                                                  lambda: circle_box(circle), lambda: False)

    for shape in (adapted_text, adapted_circle):
        show(shape)
