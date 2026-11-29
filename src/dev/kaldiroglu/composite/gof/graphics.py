"""GoF Motivation (p. 163): a drawing editor's graphics, and a picture made of graphics.

| GoF role  | Class                       |
|-----------|-----------------------------|
| Component | `Graphic`                   |
| Leaf      | `Line`, `Rectangle`, `Text` |
| Composite | `Picture`                   |
| Client    | `draw_the_tree`             |

`Graphic` is an abstract base class with the child operations on it, as GoF declare them:
the transparent side of GoF implementation issue 4 (declaring the child management
operations), p. 167. On p. 168 GoF write: "We have emphasized transparency over safety in
this pattern." So a client never asks whether it holds a leaf or a picture, and the price is
that `add` on a line is a call any checker accepts, which fails when it runs.
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    """A position on the drawing."""

    x: int
    y: int

    def translated_by(self, dx: int, dy: int) -> Point:
        return Point(self.x + dx, self.y + dy)

    def __str__(self) -> str:
        return f"({self.x}, {self.y})"


class Graphic(ABC):
    """The Component (GoF Participants, p. 165): a line, a text and a whole picture are all
    graphics, so a client treats one line and a whole drawing in the same way."""

    @abstractmethod
    def draw(self, at: Point) -> None:
        """Draws this graphic at `at`."""

    # Child management: it has a meaning for a picture, and is an error for a leaf.

    def add(self, child: Graphic) -> None:
        """Raises `TypeError`: a primitive graphic has no children. `Picture` overrides it."""
        raise TypeError(f"{type(self).__name__} is a leaf and cannot contain children")

    def remove(self, child: Graphic) -> None:
        raise TypeError(f"{type(self).__name__} is a leaf and cannot contain children")

    def get_child(self, index: int) -> Graphic:
        raise TypeError(f"{type(self).__name__} is a leaf and has no children")

    @property
    def children(self) -> tuple[Graphic, ...]:
        """The children: none for a leaf.

        Unlike `add`, a read-only view of the children has a meaning for a leaf too. GoF
        implementation issue 3 (maximizing the Component interface), p. 167: "if we view a
        Leaf as a Component that never has children", the default never returns any.
        """
        return ()

    def __iter__(self) -> Iterator[Graphic]:
        return iter(self.children)

    @property
    def is_composite(self) -> bool:
        """Whether this graphic can hold children.

        GoF implementation issue 4 (declaring the child management operations) offers
        `GetComposite` for this on p. 168, because a client sometimes needs to know. Asking
        this is cheaper and safer than letting a client test the class.
        """
        return False


@dataclass(eq=False)
class Line(Graphic):
    """A Leaf: it draws itself, and inherits the failing child operations."""

    length: int

    def draw(self, at: Point) -> None:
        print(f"Line of length {self.length} drawn at {at}")


@dataclass(eq=False)
class Rectangle(Graphic):
    """A Leaf, with no children, like `Line`."""

    width: int
    height: int

    def draw(self, at: Point) -> None:
        print(f"Rectangle {self.width}x{self.height} drawn at {at}")


@dataclass(eq=False)
class Text(Graphic):
    """A Leaf: a run of text on the drawing."""

    content: str

    def draw(self, at: Point) -> None:
        print(f'Text "{self.content}" drawn at {at}')


class Picture(Graphic):
    """The Composite: a graphic made of graphics, which may be other pictures, to any depth.

    `draw` passes the request to each child. Nothing here asks "is this a line or a
    picture?"; the call goes to each child, and each child knows what it is.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self._children: list[Graphic] = []

    def draw(self, at: Point) -> None:
        print(f'Picture "{self.name}" drawing {len(self._children)} child graphic(s) at {at}:')
        for child in self._children:
            child.draw(at)  # a leaf or another picture: the same call

    def add(self, child: Graphic) -> None:
        self._children.append(child)

    def remove(self, child: Graphic) -> None:
        self._children.remove(child)

    def get_child(self, index: int) -> Graphic:
        return self._children[index]

    @property
    def children(self) -> tuple[Graphic, ...]:
        return tuple(self._children)

    def __len__(self) -> int:
        return len(self._children)

    @property
    def is_composite(self) -> bool:
        return True


def sample_drawing() -> Picture:
    """Two primitives and a picture inside the picture."""
    drawing = Picture("drawing")
    drawing.add(Line(100))
    drawing.add(Text("Composite"))
    logo = Picture("logo")
    logo.add(Rectangle(40, 20))
    logo.add(Line(40))
    drawing.add(logo)  # a picture inside a picture
    return drawing


def draw_the_tree() -> None:
    """One draw for the whole tree, the same call on a leaf, and add on a leaf."""
    print("--- Drawing the whole tree with one call ---")
    sample_drawing().draw(Point(0, 0))

    print()
    print("--- The client treats a leaf exactly the same way ---")
    anything: Graphic = Text("a lone leaf")
    anything.draw(Point(5, 5))  # the same call, and no type test

    print()
    print("--- Transparency has a price: leaves reject child operations ---")
    try:
        anything.add(Line(1))
    except TypeError as error:
        print(f"Rejected as expected: {error}")
