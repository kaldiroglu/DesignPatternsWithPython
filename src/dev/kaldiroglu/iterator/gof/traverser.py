"""GoF's internal iterator: the traverser runs the loop, and a subclass handles each item."""

from abc import ABC, abstractmethod

from dev.kaldiroglu.iterator.gof.common import Employee, listed
from dev.kaldiroglu.iterator.gof.solution import AbstractList, sample_list


class ListTraverser[T](ABC):
    """An internal iterator: GoF's `ListTraverser`.

    The traverser runs the loop, and a subclass says what to do with each item in
    `process_item`. Returning `False` stops the walk early. The client writes no loop at
    all, but it also cannot walk two lists side by side, because each traverser runs its
    own loop to the end. That is GoF implementation issue 1 (who controls the iteration?).
    """

    def __init__(self, items: AbstractList[T]) -> None:
        self._iterator = items.create_iterator()

    def traverse(self) -> bool:
        """True if every item was processed, False if the walk stopped early."""
        self._iterator.first()
        while not self._iterator.is_done():
            if not self.process_item(self._iterator.current_item()):
                return False
            self._iterator.next()
        return True

    @abstractmethod
    def process_item(self, item: T) -> bool: ...


class PrintNEmployees(ListTraverser[Employee]):
    """GoF's `PrintNEmployees`: an internal iterator that stops after the first n."""

    def __init__(self, employees: AbstractList[Employee], total: int) -> None:
        super().__init__(employees)
        self._total = total
        self._lines: list[str] = []

    def process_item(self, item: Employee) -> bool:
        self._lines.append(item.name)
        return len(self._lines) < self._total

    @property
    def lines(self) -> tuple[str, ...]:
        return tuple(self._lines)


def internal_iterator() -> None:
    """An internal iterator: the traverser runs the loop, and PrintNEmployees stops it after two."""
    first_two = PrintNEmployees(sample_list(), 2)
    finished = first_two.traverse()
    print(f"First two: {listed(first_two.lines)}, walked to the end: {finished}")
