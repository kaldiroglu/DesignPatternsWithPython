"""The class adapter: `TextShape` inherits from `TextView` and from `Shape`.

GoF write it in C++ as `class TextShape : public Shape, private TextView`: "one inheritance
branch to inherit the interface and another branch to inherit the implementation" (p. 146).
Python allows two base classes, so the class has both. `Shape` is a protocol; inheriting from
it is not required, and it shows the class's second role on its first line.

The order of the bases matters. `TextView` comes first, so its `is_empty` comes before the
empty `is_empty` of `Shape` in the method resolution order. The class does not write
`is_empty`: it inherits it from the adaptee. It has no adaptee attribute, and its
`bounding_box` calls the `get_origin` and `get_extent` it inherits.

What it costs: the class adapts `TextView` itself. A subclass of `TextView` made elsewhere
cannot be passed to it, as it can to the object adapter.
"""

from dev.kaldiroglu.adapter.gof.common import (
    BoundingBox,
    Manipulator,
    Point,
    Shape,
    TextManipulator,
    TextView,
)


class TextShape(TextView, Shape):
    """The Adapter, as a class adapter: a `TextView` that is also a `Shape`."""

    def bounding_box(self) -> BoundingBox:
        origin = self.get_origin()  # inherited from TextView
        extent = self.get_extent()  # inherited from TextView
        return BoundingBox(origin, Point(origin.x + extent.x, origin.y + extent.y))

    def create_manipulator(self) -> Manipulator:
        return TextManipulator(self)
