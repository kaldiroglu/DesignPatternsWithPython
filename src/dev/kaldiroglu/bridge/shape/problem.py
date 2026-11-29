"""The design without the pattern: the device is a subclass of the shape.

Every shape the editor can draw is a class, and so is every pair of shape and device,
because the device is chosen by the class that is created.

Problem: three shapes and two devices are six leaf classes, under four abstract ones. A
third device is one more class for each shape, and a fourth shape is one more class for
each device. A shape cannot move to another device after it exists: the device is its
class, and there is no attribute to change.
"""

from abc import ABC, abstractmethod


class Shape(ABC):
    """The root of the shape classes. What a shape can do is not the problem; the problem
    is the classes under it, where the device is a subclass."""

    def __init__(self, name: str) -> None:
        self.name = name

    def __str__(self) -> str:
        return f"{self.name} ({type(self).__name__})"

    @abstractmethod
    def draw(self) -> None: ...

    @abstractmethod
    def erase(self) -> None: ...


class Circle(Shape, ABC):
    """One shape. It cannot draw itself: only its subclasses for each device can."""


class Rectangle(Shape, ABC):
    """One shape. It cannot draw itself: only its subclasses for each device can."""


class Triangle(Shape, ABC):
    """One shape. It cannot draw itself: only its subclasses for each device can."""


class CircleMacOS(Circle):
    def draw(self) -> None:
        print("CircleMacOS: Drawing a circle.")

    def erase(self) -> None:
        print("CircleMacOS: Erasing a circle.")


class CircleXWindows(Circle):
    def draw(self) -> None:
        print("XWindows: Drawing a circle.")

    def erase(self) -> None:
        print("XWindows: Erasing a circle.")


class RectangleMacOS(Rectangle):
    def draw(self) -> None:
        print("MacOS: Drawing a rectangle.")

    def erase(self) -> None:
        print("MacOS: Erasing a rectangle.")


class RectangleXWindows(Rectangle):
    def draw(self) -> None:
        print("XWindows: Drawing a rectangle.")

    def erase(self) -> None:
        print("XWindows: Erasing a rectangle.")


class TriangleMacOS(Triangle):
    """One cell of the grid: a triangle, on MacOS. Adding the triangle cost three classes:
    `Triangle` and one for each device."""

    def draw(self) -> None:
        print("  MacOS: drawing a triangle.")

    def erase(self) -> None:
        print("  MacOS: erasing a triangle.")


class TriangleXWindows(Triangle):
    """One cell of the grid: a triangle, on XWindows."""

    def draw(self) -> None:
        print("  XWindows: drawing a triangle.")

    def erase(self) -> None:
        print("  XWindows: erasing a triangle.")


def every_shape() -> None:
    """Every shape on every device, one class each, and what that costs."""
    everything: list[Shape] = [
        CircleMacOS("circle"), CircleXWindows("circle"),
        RectangleMacOS("rectangle"), RectangleXWindows("rectangle"),
        TriangleMacOS("triangle"), TriangleXWindows("triangle")]

    print("Every shape the editor can draw, one class each:")
    for shape in everything:
        print(shape)
        shape.draw()

    print("""
What this design cannot do:
  move a shape to another device after it exists
                              no method, and no way to write one
  add a device                one new class per shape kind
  add a shape kind            one new class per device

The device is the class. An object cannot change its class, so a
CircleMacOS is a MacOS circle for as long as it lives.""")

    kinds = Shape.__subclasses__()
    leaves = [leaf for kind in kinds for leaf in kind.__subclasses__()]
    devices = len(leaves) // len(kinds)
    print(f"\n{len(kinds)} kinds x {devices} devices = {len(leaves)} leaf classes, "
          f"plus {len(kinds) + 1} abstract ones.")
    print("shape.solution covers the same ground with 3 shapes + 2 drawers.")
