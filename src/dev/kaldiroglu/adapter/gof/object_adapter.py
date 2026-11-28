"""The object adapter: `TextShape` holds a `TextView` and translates each call to it.

This is GoF's object adapter (p. 147). One adapter class can wrap any `TextView`, or any
object of a subclass of it, because it holds the object instead of inheriting its class.
"""

from dev.kaldiroglu.adapter.gof.common import (
    BoundingBox,
    Manipulator,
    Point,
    TextManipulator,
    TextView,
)


class TextShape:
    """The Adapter: a `TextView`, used as a `Shape`."""

    def __init__(self, text_view: TextView) -> None:
        self._text_view = text_view

    def bounding_box(self) -> BoundingBox:
        """The adaptation: a box made from the text view's origin and extent."""
        origin = self._text_view.get_origin()
        extent = self._text_view.get_extent()
        return BoundingBox(origin, Point(origin.x + extent.x, origin.y + extent.y))

    def create_manipulator(self) -> Manipulator:
        """What the text view cannot do: the adapter adds it."""
        return TextManipulator(self)

    def is_empty(self) -> bool:
        """The names are the same, so the adapter passes the call on."""
        return self._text_view.is_empty()

    def __str__(self) -> str:
        return f"TextShape wrapping {self._text_view}"
