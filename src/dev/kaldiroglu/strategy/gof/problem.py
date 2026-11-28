"""GoF's example before the pattern: the composition breaks its own lines, chosen by a flag."""

from collections.abc import Sequence

from dev.kaldiroglu.strategy.gof.common import MEASURE, PARAGRAPH, Component, Layout

class Composition:
    """GoF's example before the pattern: the text object breaks its own lines.

    Design Patterns, p. 315: "There are many algorithms for breaking a stream of text into
    lines. Hard-wiring all such algorithms into the classes that require them isn't
    desirable for several reasons." This class is that hard-wiring, and the three reasons
    GoF give can be seen in it:

    - "Clients get more complex if they include the line breaking code." This class is a
      text object that is also a typesetter. Most of its code is about laying out lines,
      and little of it is about being a document.
    - "Different algorithms will be appropriate at different times." The `quality` flag
      is that sentence made into a parameter. It is a branch that every future algorithm
      must be added to.
    - "It's difficult to add new algorithms or vary existing ones when line breaking is an
      integral part of a Composition." A third algorithm is a third branch in a method
      that already works for two.
    """

    def __init__(self, components: Sequence[Component], line_width: int, quality: bool) -> None:
        self._components = list(components)
        self._line_width = line_width
        self._quality = quality

    def repair(self) -> Layout:
        """Break the components into lines.

        Two algorithms, one method, one flag. The flag is the whole problem: a caller who
        wants a third algorithm has nothing to pass, and the class cannot accept one without
        an edit to this method.
        """
        return self._best_fit() if self._quality else self._first_fit()

    def _first_fit(self) -> Layout:
        """Fill each line until the next component does not fit. Fast, and leaves uneven gaps."""
        lines: list[list[Component]] = [[]]
        used = 0
        for component in self._components:
            line = lines[-1]
            needed = component.width + 1 if line else component.width
            if line and line[-1].breakable and used + needed > self._line_width:
                lines.append([component])
                used = component.width
            else:
                line.append(component)
                used += needed
        return Layout(lines, self._line_width)

    def _best_fit(self) -> Layout:
        """Look at the whole paragraph and make the lines even, which is the idea of TeX.

        It is written here, in the same class as the fast algorithm, and that is what GoF
        object to: two unrelated algorithms share a class because one object needs both.
        The greedy pass below is the same code as `_first_fit`, copied, because this
        algorithm needs it as a helper for any width, and `_first_fit` works only at the
        composition's own width.
        """
        lines = len(self._greedy(self._line_width))
        widest = max((component.width for component in self._components), default=1)
        best = next((width for width in range(widest, self._line_width + 1)
                     if len(self._greedy(width)) <= lines), self._line_width)
        return Layout(self._greedy(best), self._line_width)

    def _greedy(self, width: int) -> list[list[Component]]:
        lines: list[list[Component]] = [[]]
        used = 0
        for component in self._components:
            line = lines[-1]
            needed = component.width + 1 if line else component.width
            if line and line[-1].breakable and used + needed > width:
                lines.append([component])
                used = component.width
            else:
                line.append(component)
                used += needed
        return lines


def break_with_a_flag() -> None:
    """Breaks one paragraph with both algorithms inside the composition, chosen by a flag."""
    words = [Component.word(word) for word in PARAGRAPH.split(" ")]

    for quality in [False, True]:
        layout = Composition(words, MEASURE, quality).repair()
        print(f"quality = {str(quality).lower()}, worst slack {layout.worst_slack}:")
        for line in layout.render():
            print(f"  |{line}")
    print("Both algorithms are private methods of the composition.")
    print("A boolean set in the constructor chooses one.")
    print("A third algorithm does not fit in a boolean.")
