"""GoF's Motivation (p. 175) with the pattern: a text view embellished by decorators.

| GoF role          | Class                                 |
|-------------------|---------------------------------------|
| Component         | `VisualComponent`, a protocol         |
| ConcreteComponent | `TextView`                            |
| Decorator         | `Decorator`                           |
| ConcreteDecorator | `BorderDecorator`, `ScrollDecorator`  |

Four classes give every combination and every order. There is one scrollbar drawing, and a
third embellishment is one more class.
"""

from typing import Protocol, runtime_checkable

from dev.kaldiroglu.decorator.gof import visual_problem
from dev.kaldiroglu.decorator.gof.canvas import Canvas, wrap


@runtime_checkable
class VisualComponent(Protocol):
    """The Component. GoF, p. 177: it "defines the interface for objects that can have
    responsibilities added to them dynamically".

    It follows GoF implementation issue 3 (keeping Component classes lightweight), p. 179:
    it defines members and stores no data. Every decorator pays for what a Component
    carries, so a heavy Component makes decorators too costly to use in quantity.
    """

    @property
    def width(self) -> int:
        """The width, with everything wrapped around it."""
        ...

    @property
    def height(self) -> int:
        """The height, with everything wrapped around it."""
        ...

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        """Draws the component with its top-left corner at (x, y)."""
        ...


class TextView:
    """The ConcreteComponent. GoF, p. 177: it "defines an object to which additional
    responsibilities can be attached". It knows nothing about borders or scrollbars, and it never changes when a new
    embellishment is invented."""

    def __init__(self, content_width: int, content_height: int, text: str) -> None:
        self._content_width = content_width
        self._content_height = content_height
        self._text = text

    @property
    def width(self) -> int:
        return self._content_width

    @property
    def height(self) -> int:
        return self._content_height

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        for i, line in enumerate(wrap(self._text, self._content_width, self._content_height)):
            canvas.text(x, y + i, line)


class Decorator:
    """The Decorator. GoF, p. 177: it "maintains a reference to a Component object and
    defines an interface that conforms to Component's interface".

    It has the members of a `VisualComponent`, so a decorated object can go wherever an
    undecorated one can, including inside another decorator. It holds a `VisualComponent`
    and forwards to it, so by default it changes nothing. A subclass replaces a member, does
    its own work and forwards; what it does not replace keeps working.
    """

    def __init__(self, component: VisualComponent) -> None:
        self._component = component

    @property
    def component(self) -> VisualComponent:
        """The wrapped component. A subclass draws it, then adds its own embellishment."""
        return self._component

    @property
    def width(self) -> int:
        return self._component.width

    @property
    def height(self) -> int:
        return self._component.height

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self._component.draw(canvas, x, y)


class BorderDecorator(Decorator):
    """A ConcreteDecorator: adds a border to whatever it wraps (GoF, p. 181).

    It decorates a `TextView`, a `ScrollDecorator` or another `BorderDecorator`, because it
    needs only the `VisualComponent` members.
    """

    @property
    def width(self) -> int:
        return self.component.width + 2

    @property
    def height(self) -> int:
        return self.component.height + 2

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self.component.draw(canvas, x + 1, y + 1)  # forward the request,
        self._draw_border(canvas, x, y)             # then add this decorator's own work

    def _draw_border(self, canvas: Canvas, x: int, y: int) -> None:
        canvas.rectangle(x, y, self.width, self.height)


class ScrollDecorator(Decorator):
    """A ConcreteDecorator: adds a vertical scrollbar to whatever it wraps. GoF's Sample
    Code shows `BorderDecorator` and adds, on p. 182: "A similar implementation would follow
    for ScrollDecorator". This is the one scrollbar drawing of this module."""

    @property
    def width(self) -> int:
        return self.component.width + 1

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self.component.draw(canvas, x, y)
        self._draw_scrollbar(canvas, x + self.component.width, y)

    def _draw_scrollbar(self, canvas: Canvas, x: int, y: int) -> None:
        canvas.put(x, y, "^")
        for i in range(1, self.height - 1):
            canvas.put(x, y + i, "#")
        canvas.put(x, y + self.height - 1, "v")


def render(component: VisualComponent) -> str:
    """Draws any component on a canvas of exactly its own size and returns the picture."""
    canvas = Canvas(component.width, component.height)
    component.draw(canvas, 0, 0)
    return str(canvas)


def _show(caption: str, picture: str) -> None:
    print(f"\n{caption}\n{picture}")


def two_decorators() -> None:
    """GoF's Motivation by decorating: two classes, every combination."""
    print("--- solution: two decorators, composed ----------------------------------")
    text = TextView(5, 2, "hello there")
    _show("BorderDecorator(ScrollDecorator(text))",
          render(BorderDecorator(ScrollDecorator(text))))
    _show("ScrollDecorator(BorderDecorator(text))",
          render(ScrollDecorator(BorderDecorator(text))))
    _show("BorderDecorator(BorderDecorator(text))",
          render(BorderDecorator(BorderDecorator(text))))
    print("\nTwo decorator classes, three chains, three pictures.")


def both_designs() -> None:
    """GoF's Motivation both ways: the same pictures, by subclassing and by decorating."""
    rule = "=" * 72
    print(f"{rule}\nGoF Motivation (p. 175) — a TextView with a border and a scrollbar\n{rule}")
    print()
    visual_problem.one_subclass_per_combination()
    print()
    two_decorators()
