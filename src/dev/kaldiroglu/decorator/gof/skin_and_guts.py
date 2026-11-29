"""GoF implementation issue 4 (changing the skin of an object versus changing its guts),
pp. 179-180, worked on GoF's own border.

A decorator is the skin: it wraps a component that knows nothing about it. Which border to
draw is a decision inside the decorator, and a decorator that answers it with a branch must
be edited for every new answer. So here the two patterns are stacked, each doing the job it
is good at:

| Class                                          | Role                               |
|------------------------------------------------|------------------------------------|
| `SwitchingBorderDecorator`                     | Decorator; a `match` on a `Style`  |
| `StyledBorderDecorator`                        | Decorator, and Strategy's context  |
| `BorderStyle`                                  | Strategy, a protocol               |
| `SolidBorder`, `DashedBorder`, `ThickBorder`   | ConcreteStrategy                   |

Use a decorator when the object must not know, and a strategy when the object is yours to
design and the variation is one decision inside it. GoF add, on p. 179, that strategies are
a better choice "where the Component class is intrinsically heavyweight".
"""

from enum import Enum, auto
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.decorator.gof.canvas import Canvas
from dev.kaldiroglu.decorator.gof.visual_solution import Decorator, VisualComponent


@runtime_checkable
class BorderStyle(Protocol):
    """The Strategy: how a border is drawn. `width` and `height` are the full size, both
    edges included."""

    def stroke(self, canvas: Canvas, x: int, y: int, width: int, height: int) -> None: ...


class SolidBorder:
    """A ConcreteStrategy: an unbroken outline of `+`, `-` and `|`."""

    def stroke(self, canvas: Canvas, x: int, y: int, width: int, height: int) -> None:
        canvas.rectangle(x, y, width, height)


class DashedBorder:
    """A ConcreteStrategy: every other cell of the outline is left blank."""

    def stroke(self, canvas: Canvas, x: int, y: int, width: int, height: int) -> None:
        for i in range(1, width - 1):
            char = "-" if i % 2 == 1 else " "
            canvas.put(x + i, y, char)
            canvas.put(x + i, y + height - 1, char)
        for i in range(1, height - 1):
            char = "|" if i % 2 == 1 else " "
            canvas.put(x, y + i, char)
            canvas.put(x + width - 1, y + i, char)
        for corner_x, corner_y in ((x, y), (x + width - 1, y), (x, y + height - 1),
                                   (x + width - 1, y + height - 1)):
            canvas.put(corner_x, corner_y, "+")


class ThickBorder:
    """A ConcreteStrategy: one character, all the way round."""

    def stroke(self, canvas: Canvas, x: int, y: int, width: int, height: int) -> None:
        for i in range(width):
            canvas.put(x + i, y, "#")
            canvas.put(x + i, y + height - 1, "#")
        for i in range(height):
            canvas.put(x, y + i, "#")
            canvas.put(x + width - 1, y + i, "#")


class Style(Enum):
    """The closed list of styles of the switching design. A new style is an edit here."""

    SOLID = auto()
    DASHED = auto()
    THICK = auto()


class SwitchingBorderDecorator(Decorator):
    """A border decorator that decides how to draw with a branch: the design most people
    write first.

    As a decorator it is right: the component it wraps still knows nothing about borders.
    The problem is one level down. Every style must be named in `Style` and handled in
    `draw`, so a fourth style is an edit to a class the other three depend on.
    """

    def __init__(self, component: VisualComponent, style: Style) -> None:
        super().__init__(component)
        self._style = style

    @property
    def width(self) -> int:
        return self.component.width + 2

    @property
    def height(self) -> int:
        return self.component.height + 2

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self.component.draw(canvas, x + 1, y + 1)
        width, height = self.width, self.height
        match self._style:
            case Style.SOLID:
                canvas.rectangle(x, y, width, height)
            case Style.DASHED:
                for i in range(1, width - 1):
                    char = "-" if i % 2 == 1 else " "
                    canvas.put(x + i, y, char)
                    canvas.put(x + i, y + height - 1, char)
                for i in range(1, height - 1):
                    char = "|" if i % 2 == 1 else " "
                    canvas.put(x, y + i, char)
                    canvas.put(x + width - 1, y + i, char)
                for corner_x, corner_y in ((x, y), (x + width - 1, y), (x, y + height - 1),
                                           (x + width - 1, y + height - 1)):
                    canvas.put(corner_x, corner_y, "+")
            case Style.THICK:
                for i in range(width):
                    canvas.put(x + i, y, "#")
                    canvas.put(x + i, y + height - 1, "#")
                for i in range(height):
                    canvas.put(x, y + i, "#")
                    canvas.put(x + width - 1, y + i, "#")


class StyledBorderDecorator(Decorator):
    """The same border, with the style decision moved into a `BorderStyle` object.

    The Decorator is the skin: this class wraps a `VisualComponent` that does not know it.
    The Strategy is the guts: this class was designed with a hook, and holds the object that
    fills it. A fourth style is a new class, and nothing here changes. Its `draw` names no
    concrete style and has no branch.
    """

    def __init__(self, component: VisualComponent, style: BorderStyle) -> None:
        super().__init__(component)
        self._style = style

    @property
    def width(self) -> int:
        return self.component.width + 2

    @property
    def height(self) -> int:
        return self.component.height + 2

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self.component.draw(canvas, x + 1, y + 1)  # the skin: forward to what it wraps
        self._style.stroke(canvas, x, y, self.width, self.height)  # the guts: ask
