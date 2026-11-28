"""The Client: the drawing editor. It works with every shape through `Shape`.

The loop treats a line, two text views behind the object adapter and one behind the class
adapter in the same way. It never learns that some of them are text views.
"""

from dev.kaldiroglu.adapter.gof import class_adapter, object_adapter
from dev.kaldiroglu.adapter.gof.common import LineShape, Point, Shape, TextView


def show(shape: Shape) -> None:
    """Prints a shape, its bounding box and whether it is empty, then manipulates it."""
    print(shape)
    print(f"  bounding_box = {shape.bounding_box()}")
    print(f"  is_empty     = {shape.is_empty()}")
    shape.create_manipulator().manipulate()


def drawing_editor() -> None:
    """A line and three adapted text views, all used through `Shape`."""
    drawing: list[Shape] = [
        LineShape(Point(0, 0), Point(40, 30)),
        # The object adapter holds a TextView.
        object_adapter.TextShape(TextView(Point(10, 10), 100, 20, "Hello, Adapter")),
        # The object adapter around an empty text: is_empty asks the TextView.
        object_adapter.TextShape(TextView(Point(5, 5), 0, 0, "")),
        # The class adapter is a TextView and a Shape.
        class_adapter.TextShape(Point(50, 50), 80, 16, "Class adapter"),
    ]

    for shape in drawing:
        show(shape)
