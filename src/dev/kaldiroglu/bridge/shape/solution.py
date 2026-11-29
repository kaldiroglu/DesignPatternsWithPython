"""The Bridge: a shape holds a drawing device, and the device offers only primitive
operations.

The mistake this example prevents: a drawer with `draw_circle` and `draw_rectangle` on it,
one method for each shape. Then a new `Triangle` forces every drawer to grow a
`draw_triangle`, and the two sides are no longer independent. GoF Participants (p. 154)
say of the Implementor: "This interface doesn't have to correspond exactly to
Abstraction's interface; in fact the two interfaces can be quite different."

So `ShapeDrawer` has three primitive operations, `draw_line`, `draw_arc` and `clear`, and
each shape builds its drawing from them: a circle is one arc, a rectangle four lines, a
triangle three. MacOS draws an arc with one call; XWindows has no arc call and draws
sixteen short lines instead. The circle never learns why. This is the same detail as GoF's
Presentation Manager rectangle in the Sample Code (p. 159), in a second example.
"""

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@runtime_checkable
class ShapeDrawer(Protocol):
    """The Implementor: what a shape may ask of a drawing device. Every member is a
    primitive operation of the device, not an operation of a shape."""

    def draw_line(self, x1: int, y1: int, x2: int, y2: int) -> None: ...

    def draw_arc(self, center_x: int, center_y: int, radius: int, start_degrees: int,
                 sweep_degrees: int) -> None: ...

    def clear(self, x: int, y: int, width: int, height: int) -> None: ...


class AbstractShapeDrawer(ABC):
    """What the two devices share: a name, and a record of every call, so that a test can
    check what a shape asked for. `calls` is not on `ShapeDrawer`: the Implementor keeps
    only primitive operations, and the record is only how the examples are watched."""

    def __init__(self, name: str) -> None:
        self.name = name
        self._calls: list[str] = []

    @property
    def calls(self) -> tuple[str, ...]:
        """What this device was asked to do, in order."""
        return tuple(self._calls)

    def reset_calls(self) -> None:
        self._calls.clear()

    def _record(self, call: str) -> None:
        self._calls.append(call)
        print(f"  {self.name}: {call}")

    @abstractmethod
    def draw_line(self, x1: int, y1: int, x2: int, y2: int) -> None: ...

    @abstractmethod
    def draw_arc(self, center_x: int, center_y: int, radius: int, start_degrees: int,
                 sweep_degrees: int) -> None: ...

    @abstractmethod
    def clear(self, x: int, y: int, width: int, height: int) -> None: ...


class MacOSDrawer(AbstractShapeDrawer):
    """A ConcreteImplementor whose device draws arcs itself: one call in, one call out."""

    def __init__(self, name: str = "MacOS") -> None:
        super().__init__(name)

    def draw_line(self, x1: int, y1: int, x2: int, y2: int) -> None:
        self._record(f"line ({x1},{y1}) -> ({x2},{y2})")

    def draw_arc(self, center_x: int, center_y: int, radius: int, start_degrees: int,
                 sweep_degrees: int) -> None:
        self._record(f"arc r={radius} from {start_degrees} sweep {sweep_degrees}")

    def clear(self, x: int, y: int, width: int, height: int) -> None:
        self._record(f"clear {width}x{height} at ({x},{y})")


def _rounded(value: float) -> int:
    """Rounds half up, so a point exactly between two pixels always goes the same way."""
    return math.floor(value + 0.5)


class XWindowsDrawer(AbstractShapeDrawer):
    """A ConcreteImplementor whose device has no arc call. It cannot do what it was asked,
    so it builds the arc from the primitive it has: sixteen short lines."""

    SEGMENTS = 16
    """How many lines make one arc."""

    def __init__(self, name: str = "XWindows") -> None:
        super().__init__(name)

    def draw_line(self, x1: int, y1: int, x2: int, y2: int) -> None:
        self._record(f"line ({x1},{y1}) -> ({x2},{y2})")

    def draw_arc(self, center_x: int, center_y: int, radius: int, start_degrees: int,
                 sweep_degrees: int) -> None:
        def point(degrees: int) -> tuple[int, int]:
            angle = math.radians(degrees)
            return (center_x + _rounded(radius * math.cos(angle)),
                    center_y + _rounded(radius * math.sin(angle)))

        previous = point(start_degrees)
        for i in range(1, self.SEGMENTS + 1):
            current = point(start_degrees + sweep_degrees * i // self.SEGMENTS)
            self.draw_line(*previous, *current)
            previous = current

    def clear(self, x: int, y: int, width: int, height: int) -> None:
        self._record(f"clear {width}x{height} at ({x},{y})")


@dataclass
class Shape(ABC):
    """The Abstraction: a shape that holds a device and never asks which one.

    The device can change on a shape that already exists: `circle.drawer = XWindowsDrawer()`.
    Every subclass draws only with `ShapeDrawer` primitive operations, so `Triangle` was
    added without changing a drawer.
    """

    name: str
    drawer: ShapeDrawer

    @abstractmethod
    def draw(self) -> None: ...

    @abstractmethod
    def erase(self) -> None: ...


@dataclass
class Circle(Shape):
    """A RefinedAbstraction: a circle is one arc, all the way round."""

    center_x: int
    center_y: int
    radius: int

    def draw(self) -> None:
        self.drawer.draw_arc(self.center_x, self.center_y, self.radius, 0, 360)

    def erase(self) -> None:
        self.drawer.clear(self.center_x - self.radius, self.center_y - self.radius,
                          self.radius * 2, self.radius * 2)


@dataclass
class Rectangle(Shape):
    """A RefinedAbstraction: a rectangle is four lines."""

    x: int
    y: int
    width: int
    height: int

    def draw(self) -> None:
        x, y, right, bottom = self.x, self.y, self.x + self.width, self.y + self.height
        self.drawer.draw_line(x, y, right, y)
        self.drawer.draw_line(right, y, right, bottom)
        self.drawer.draw_line(right, bottom, x, bottom)
        self.drawer.draw_line(x, bottom, x, y)

    def erase(self) -> None:
        self.drawer.clear(self.x, self.y, self.width, self.height)


@dataclass
class Triangle(Shape):
    """A RefinedAbstraction added after both drawers were written. Neither drawer
    changed."""

    x1: int
    y1: int
    x2: int
    y2: int
    x3: int
    y3: int

    def draw(self) -> None:
        self.drawer.draw_line(self.x1, self.y1, self.x2, self.y2)
        self.drawer.draw_line(self.x2, self.y2, self.x3, self.y3)
        self.drawer.draw_line(self.x3, self.y3, self.x1, self.y1)

    def erase(self) -> None:
        xs, ys = (self.x1, self.x2, self.x3), (self.y1, self.y2, self.y3)
        self.drawer.clear(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))


def one_circle_two_devices() -> None:
    """Three shapes, two devices, and one circle that moves between them."""
    mac = MacOSDrawer()
    x = XWindowsDrawer()

    print("A circle on MacOS:")
    circle = Circle("circle", mac, 50, 50, 20)
    circle.draw()
    print(f"  -> {len(mac.calls)} device call(s)")

    print("\nThe same circle object, moved to XWindows at run time:")
    circle.drawer = x
    circle.draw()
    print(f"  -> {len(x.calls)} device call(s), because XWindows has no arc")

    print("\nA rectangle, then a triangle, both on MacOS:")
    mac.reset_calls()
    Rectangle("rectangle", mac, 10, 10, 40, 20).draw()
    Triangle("triangle", mac, 0, 0, 20, 0, 10, 15).draw()
    print(f"  -> {len(mac.calls)} device call(s): 4 lines + 3 lines")

    print("\nTriangle was added after both drawers were written.")
    print("Neither drawer changed. That is what m + n buys.")
