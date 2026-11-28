"""GoF's example after the pattern: the composition holds a Compositor.

GoF roles: `Compositor` is the Strategy, `SimpleCompositor`, `TeXCompositor` and
`ArrayCompositor` are ConcreteStrategies, and `Composition` is the Context.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Protocol, Self, runtime_checkable

from dev.kaldiroglu.strategy.gof.common import MEASURE, PARAGRAPH, Component, Layout


@runtime_checkable
class Compositor(Protocol):
    """The Strategy, with GoF's own name for it.

    Design Patterns, p. 315: "We can avoid these problems by defining classes that
    encapsulate different line breaking algorithms. An algorithm that's encapsulated in this
    way is called a strategy."

    It is given the components and the width, and answers where the lines break. It does
    not own the text, does not know what a document is, and cannot decide whether it should
    be the algorithm in use.
    """

    @property
    def name(self) -> str:
        """What this algorithm calls itself, for a test or a status bar to read."""
        ...

    def compose(self, components: Sequence[Component], line_width: int) -> Layout:
        """Break the components into lines no wider than `line_width`."""
        ...


def _fill_lines(components: Sequence[Component], width: int) -> list[list[Component]]:
    """Fill each line until the next component does not fit, then start a new line."""
    lines: list[list[Component]] = [[]]
    used = 0
    for component in components:
        line = lines[-1]
        needed = component.width + 1 if line else component.width
        if line and line[-1].breakable and used + needed > width:
            lines.append([component])
            used = component.width
        else:
            line.append(component)
            used += needed
    return lines


class SimpleCompositor:
    """A ConcreteStrategy: GoF's SimpleCompositor, "which implements a simple line breaking
    strategy that determines linebreaks one at a time" (p. 316).

    Fill the line until the next component does not fit, then break. Fast, and it leaves
    whatever gap is left.
    """

    name = "SimpleCompositor"

    def compose(self, components: Sequence[Component], line_width: int) -> Layout:
        return Layout(_fill_lines(components, line_width), line_width)


class TeXCompositor:
    """A ConcreteStrategy: GoF's TeXCompositor, which "implements the TeX algorithm for
    finding linebreaks. This strategy tries to optimize linebreaks globally, that is, one
    paragraph at a time" (p. 316).

    It reads the whole paragraph before it decides anything. First it asks how many lines a
    greedy pass needs. Then it finds the narrowest column that still fits in that many
    lines, and lays the text out to that width. The result uses no more lines than the
    greedy algorithm, and it spreads the free space across all lines instead of leaving it
    on a few.

    That is the point of GoF's example: two algorithms with the same job and the same
    inputs, and different work inside. The composition cannot tell which one it holds.
    """

    name = "TeXCompositor"

    def compose(self, components: Sequence[Component], line_width: int) -> Layout:
        lines = len(_fill_lines(components, line_width))
        widest = max((component.width for component in components), default=1)
        # The narrowest column that still fits the paragraph into the same number of lines.
        best = next((width for width in range(widest, line_width + 1)
                     if len(_fill_lines(components, width)) <= lines), line_width)
        return Layout(_fill_lines(components, best), line_width)


@dataclass(frozen=True)
class ArrayCompositor:
    """A ConcreteStrategy: GoF's ArrayCompositor, which "breaks the components into lines at
    regular intervals... This is useful for breaking a collection of icons into rows, for
    example" (p. 316).

    This is the one to look at closely. It ignores the line width completely. It counts
    components, not columns, and it is still a `Compositor`. A protocol designed around
    "fit text to a width" could not have held it. Because it fits, we know that the
    protocol describes an algorithm, not one kind of algorithm.
    """

    per_line: int

    def __post_init__(self) -> None:
        if self.per_line < 1:
            raise ValueError("a row needs at least one component")

    @property
    def name(self) -> str:
        return f"ArrayCompositor({self.per_line})"

    def compose(self, components: Sequence[Component], line_width: int) -> Layout:
        rows = [components[start:start + self.per_line]
                for start in range(0, len(components), self.per_line)]
        return Layout(rows, line_width)


@dataclass
class Composition:
    """The Context: GoF's Composition, which "maintains a reference to a Compositor object"
    (p. 316).

    Compare it with `problem.Composition`. That class was a document that also did
    typesetting. This one is a document that asks. The flag is gone, both algorithms are
    gone, and what is left is what the class was always about: a list of components and the
    width they must fit into. The algorithm can be changed on a document that already
    exists: `document.compositor = TeXCompositor()`.

    GoF, p. 316: "A composition maintains a collection of Component instances... When a
    composition needs to reformat, it forwards this responsibility to its Compositor object."
    """

    line_width: int
    compositor: Compositor
    components: list[Component] = field(default_factory=list)

    def insert(self, component: Component) -> Self:
        self.components.append(component)
        return self

    def repair(self) -> Layout:
        """GoF's Repair(): give the work to whichever algorithm is in place."""
        return self.compositor.compose(list(self.components), self.line_width)


def break_with_three_compositors() -> None:
    """Breaks one paragraph with three compositors, changed on the same composition while it runs."""
    document = Composition(MEASURE, SimpleCompositor())
    for word in PARAGRAPH.split(" "):
        document.insert(Component.word(word))

    compositors: list[Compositor] = [SimpleCompositor(), TeXCompositor(), ArrayCompositor(6)]
    for compositor in compositors:
        document.compositor = compositor
        layout = document.repair()
        print(f"{document.compositor.name}, {len(layout)} lines:")
        for line in layout.render():
            print(f"  |{line}")
    print("One composition, three algorithms, and the composition names none of them.")
