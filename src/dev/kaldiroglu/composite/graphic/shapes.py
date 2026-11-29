"""Shapes on a canvas, and a canvas that holds shapes and other canvases.

| GoF role  | Class                                         |
|-----------|-----------------------------------------------|
| Component | `Graphic`, a protocol                         |
| Leaf      | `Circle`, `Ellipse`, `Triangle`, `Rectangle`  |
| Composite | `Canvas`, which also has `CompositeGraphic`   |
| Client    | the runs below                                |

`Graphic` names what everything on a canvas can do, and has no state, so it is a protocol.
`GraphicObject` is the shared base the shapes and the canvas inherit their name, color and
leaf behavior from; it is not the Component.

Child management is not on `Graphic`: it is in `CompositeGraphic`, and only `Canvas` has
it. That is the safe side of GoF implementation issue 4 (declaring the child management
operations), p. 167. A type checker refuses `Circle("c", "Red").add_graphic(...)`, because a
circle has no such method; when it runs, the call raises `AttributeError`. The price is that
code that builds a tree must hold a `Canvas`, not a `Graphic`.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar, Protocol, runtime_checkable


@runtime_checkable
class Graphic(Protocol):
    """The Component: everything on a canvas can do these, a shape or a canvas."""

    def draw(self) -> None: ...

    def erase(self) -> None: ...

    def paint(self) -> None: ...

    @property
    def shape_count(self) -> int:
        """How many shapes this is, counted through every level. A shape is one."""
        ...


@runtime_checkable
class CompositeGraphic(Protocol):
    """Child management, kept off `Graphic` on purpose."""

    def add_graphic(self, graphic: Graphic) -> None: ...

    def remove_graphic(self, graphic: Graphic) -> None: ...

    @property
    def graphics(self) -> tuple[Graphic, ...]: ...

    def list_graphic(self) -> None:
        """Prints the tree, one level of indent for each level of depth."""
        ...


class GraphicObject:
    """What everything drawable shares: a name, a color, and how a shape draws itself.

    A shape names itself with `noun`, such as "a circle", so each shape class is one line.
    `Canvas` overrides all three operations and `shape_count`.
    """

    noun: ClassVar[str] = "a graphic"

    def __init__(self, name: str, color: str) -> None:
        self.name = name
        self.color = color

    def draw(self) -> None:
        print(f"Drawing {self.noun}: {self.name}")

    def erase(self) -> None:
        print(f"Erasing {self.noun}: {self.name}")

    def paint(self) -> None:
        print(f"Painting {self.noun}: {self.name}, color {self.color}")

    @property
    def shape_count(self) -> int:
        """A shape is one."""
        return 1

    def __str__(self) -> str:
        return f'{type(self).__name__} "{self.name}", {self.color}'


class Circle(GraphicObject):
    """A Leaf. It has no children, and it has no `add_graphic` to say so."""

    noun = "a circle"


class Ellipse(GraphicObject):
    """A Leaf."""

    noun = "an ellipse"


class Triangle(GraphicObject):
    """A Leaf."""

    noun = "a triangle"


class Rectangle(GraphicObject):
    """A Leaf."""

    noun = "a rectangle"


class Canvas(GraphicObject):
    """The Composite: a canvas is a graphic, and it holds graphics.

    Being both is what makes the tree: a canvas can go on another canvas, because what is
    added only has to be a `Graphic`. Each operation does the canvas's own part and then
    passes the call to the children.
    """

    def __init__(self, name: str, color: str) -> None:
        super().__init__(name, color)
        self._elements: list[Graphic] = []

    def draw(self) -> None:
        print(f"Drawing canvas: {self.name}")
        for element in self._elements:
            element.draw()

    def erase(self) -> None:
        print(f"Erasing canvas: {self.name}")
        for element in self._elements:
            element.erase()

    def paint(self) -> None:
        print(f"Painting canvas: {self.name}, color {self.color}")
        for element in self._elements:
            element.paint()

    @property
    def shape_count(self) -> int:
        """One number for the whole tree: a shape answers 1, and a canvas adds up its
        children. Neither the client nor this class knows how deep the tree goes."""
        return sum(element.shape_count for element in self._elements)

    def add_graphic(self, graphic: Graphic) -> None:
        self._elements.append(graphic)

    def remove_graphic(self, graphic: Graphic) -> None:
        self._elements.remove(graphic)

    @property
    def graphics(self) -> tuple[Graphic, ...]:
        return tuple(self._elements)

    def __iter__(self) -> Iterator[Graphic]:
        return iter(self.graphics)

    def __len__(self) -> int:
        return len(self._elements)

    def list_graphic(self) -> None:
        for line in self._listing(""):
            print(line)

    def _listing(self, indent: str) -> Iterator[str]:
        """A nested canvas lists its own contents, not one line of its own."""
        yield f"{indent}{self}"
        for element in self._elements:
            if isinstance(element, Canvas):
                yield from element._listing(indent + "    ")
            else:
                yield f"{indent}    {element}"


@dataclass(frozen=True)
class SampleDisplay:
    """A display with three shapes on it, and the logo of two shapes inside it."""

    display: Canvas
    logo: Canvas


def sample_display() -> SampleDisplay:
    """The display every run here draws on."""
    display = Canvas("Display", "Light Green")
    display.add_graphic(Circle("Red Circle", "Red"))
    display.add_graphic(Circle("Blue Circle", "Blue"))
    display.add_graphic(Ellipse("Black Ellipse", "Black"))
    # A canvas inside a canvas: the reason for the pattern.
    logo = Canvas("Logo", "White")
    logo.add_graphic(Triangle("Triangle", "Yellow"))
    logo.add_graphic(Rectangle("Rectangle", "Green"))
    display.add_graphic(logo)
    return SampleDisplay(display, logo)


def draw() -> None:
    """The tree listed, then drawn with one call."""
    display = sample_display().display
    display.list_graphic()
    print("****************")
    display.draw()
    print("****************")


def shape_count() -> None:
    """A circle answers 1, and a canvas adds up its children."""
    sample = sample_display()
    print(f"shapes on the display: {sample.display.shape_count}")
    print(f"shapes in the logo   : {sample.logo.shape_count}")
    print(f"a single circle      : {Circle('c', 'Red').shape_count}")
    print("  The client asked one object. Five shapes answered, two of them")
    print("  a level down, and nobody wrote a loop.")


def safety() -> None:
    """What the client must hold: a Graphic to draw, a Canvas to build."""
    display = sample_display().display
    as_component: Graphic = display  # a canvas is a Graphic, so no conversion is needed
    as_component.draw()
    print(display.shape_count)  # 5, across two levels, no loop

    print()
    print("A leaf cannot be given children, and the type checker says so:")
    print('    Circle("c", "Red").add_graphic(..)   is a type error')
    print("That is the safety this package chose. Its price is that a client")
    print("building a tree must hold CompositeGraphic, not Graphic.")
