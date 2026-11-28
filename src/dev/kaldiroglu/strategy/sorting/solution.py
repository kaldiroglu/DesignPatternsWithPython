"""The pattern: a sorter object for each algorithm, and a context that chooses one.

GoF roles: `Sorter` is the Strategy, `BubbleSorter`, `QuickSorter` and `LibrarySorter`
are ConcreteStrategies, and `SortingContext` is the Context.
"""

import random
from typing import Final, Protocol, runtime_checkable


@runtime_checkable
class Sorter(Protocol):
    """The Strategy: one way of sorting a list.

    The same three algorithms as in `problem`, with the same code inside them. What changed
    is who holds them: no object that holds a sorter had to choose it.
    """

    @property
    def name(self) -> str:
        """What this algorithm is called, for a test or a message to read."""
        ...

    def sort(self, values: list[float]) -> None:
        """Sorts the list in place."""
        ...


class BubbleSorter:
    """The simplest of the three: good enough for a short list, and far too slow for a long one."""

    name = "BubbleSort"

    def sort(self, values: list[float]) -> None:
        for counter in range(len(values) - 1):
            for index in range(len(values) - 1 - counter):
                if values[index] > values[index + 1]:
                    values[index], values[index + 1] = values[index + 1], values[index]


class QuickSorter:
    """The middle case: too big for bubble sort, and small enough to sort here."""

    name = "QuickSort"

    def sort(self, values: list[float]) -> None:
        self._quicksort(values, 0, len(values) - 1)

    def _quicksort(self, a: list[float], left: int, right: int) -> None:
        if right <= left:
            return
        i = self._partition(a, left, right)
        self._quicksort(a, left, i - 1)
        self._quicksort(a, i + 1, right)

    @staticmethod
    def _partition(a: list[float], left: int, right: int) -> int:
        # The middle as pivot, so sorted input does not make the recursion deep.
        middle = (left + right) // 2
        a[middle], a[right] = a[right], a[middle]
        i, j = left, right
        while True:
            while a[i] < a[right]:
                i += 1
            j -= 1
            while a[right] < a[j] and j > left:
                j -= 1
            if i >= j:
                break
            a[i], a[j] = a[j], a[i]
        a[i], a[right] = a[right], a[i]
        return i


class LibrarySorter:
    """Gives the list to the library's own sort, which is the right answer for a big list."""

    name = "LibrarySort"

    def sort(self, values: list[float]) -> None:
        values.sort()


class SortingContext:
    """The Context, and the class this example exists for.

    Read the branch in `sorter_for`, then read the one in `problem.Sorter`. They test the
    same two thresholds, but they do different things. That class implemented three
    algorithms. This one chooses between three objects and implements none.

    So the pattern does not remove the `if` statements. It separates deciding from doing,
    and keeps the deciding in one small place. A course that says the branch disappears
    teaches something the code does not do.

    GoF list the cost among the consequences: as algorithms are added, this method grows.
    A registry keyed on the input, as `pricing.solution.CampaignBook` uses, is the usual
    next step.
    """

    BUBBLE_LIMIT: Final = 100
    """Below this many elements, this example uses bubble sort. The figure is only an example."""

    QUICK_LIMIT: Final = 1_000_000
    """At this many or more, give the list to the library."""

    def __init__(self) -> None:
        self._bubble_sorter = BubbleSorter()
        self._quick_sorter = QuickSorter()
        self._library_sorter = LibrarySorter()
        self.last_used = "none"
        """The name of the sorter the last call used, so a test can see the decision."""

    def sort(self, values: list[float]) -> None:
        """Choose an algorithm for this list, then let it do the work."""
        sorter = self.sorter_for(len(values))
        self.last_used = sorter.name
        sorter.sort(values)

    def sorter_for(self, size: int) -> Sorter:
        """The decision, on its own, and testable without sorting anything."""
        if size < self.BUBBLE_LIMIT:
            return self._bubble_sorter
        if size < self.QUICK_LIMIT:
            return self._quick_sorter
        return self._library_sorter


def sort_three_sizes() -> None:
    """Sorts lists of three sizes through the context, which chooses a sorter and implements none."""
    context = SortingContext()

    small = [5.0, 3.0, 9.0, 1.0, 7.0]
    context.sort(small)
    print(f"Sorted {small} with {context.last_used}")

    for size in [5_000, 1_000_000]:
        generator = random.Random(42)
        values = [generator.uniform(0, 1000) for _ in range(size)]
        context.sort(values)
        print(f"Sorted {size} numbers with {context.last_used}")
    print(f"For a billion numbers the context would choose "
          f"{context.sorter_for(1_000_000_000).name}, and nothing was sorted to find out.")
