"""The pattern: a department that gives out iterators instead of its lists.

GoF roles: `Department` is the Aggregate, and each walk it starts is a ConcreteIterator.
The Iterator interface is the iterator protocol of the language: `__iter__` and
`__next__`, with `StopIteration` at the end. `first_difference` and `all_differences` are
the client that the callback design could not write: they move two iterators forward
together, with `zip`.

The two walks are generators. This is what a Python developer writes: the function reads
as an ordinary loop, and each call returns a new generator object that keeps its own
position. `iterator_classes` writes the same two walks as classes with `__next__`, so that
the position, the stack and the queue, can be seen.
"""

from collections import deque
from collections.abc import Iterable, Iterator
from typing import Self

from dev.kaldiroglu.iterator.orgchart.domain import Employee


class Department:
    """The Aggregate: a department that gives out iterators instead of its lists.

    Compare the three classes of the problem. This one has no property for its members or
    its sub-departments, it never copies them, and it never calls the caller back. It
    starts a walk, and the caller decides when to ask for the next person and when to stop.

    `__iter__` is a generator, so `for employee in department` works and so do `list()`,
    `zip()` and `in`. A second order is one more generator method: `by_level()`.

    Each walk fails fast, as a `dict` does: if a department's members change while the walk
    reads them, the next step raises `RuntimeError`. The department counts the changes to
    its members, and the walk compares the count it started with on every step.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self._members: list[Employee] = []
        self._units: list[Department] = []
        self._changes = 0  # how many times the members changed; each walk checks it

    def add(self, employee: Employee) -> Self:
        self._members.append(employee)
        self._changes += 1
        return self

    def add_unit(self, unit: Department) -> Self:
        self._units.append(unit)
        return self

    def __iter__(self) -> Iterator[Employee]:
        """Members first, then each sub-department in turn: the order of the org chart."""
        yield from self._each_member()
        for unit in self._units:
            yield from unit

    def by_level(self) -> Iterator[Employee]:
        """The top level first, then the level below it: the order of the phone book."""
        waiting = deque([self])  # append at the end, take from the front
        while waiting:
            department = waiting.popleft()
            waiting.extend(department._units)
            yield from department._each_member()

    def _each_member(self) -> Iterator[Employee]:
        """This department's own members, failing if they change during the walk."""
        changes = self._changes
        for employee in self._members:
            if self._changes != changes:
                raise RuntimeError(f"{self.name} changed during iteration")
            yield employee


def sample_company(sales_head: str = "Deniz", exporter: str = "Can",
                   supporter: str = "Elif") -> Department:
    """The small company that the two orders and the change report run on."""
    export = Department("Export").add(Employee(exporter, "export"))
    sales = (Department("Sales")
             .add(Employee(sales_head, "head of sales"))
             .add(Employee("Ali", "sales"))
             .add_unit(export))
    support = Department("Support").add(Employee(supporter, "support"))
    operations = (Department("Operations")
                  .add(Employee("Mert", "head of operations"))
                  .add_unit(support))
    return (Department("Head office")
            .add(Employee("Ayse", "CEO"))
            .add_unit(sales)
            .add_unit(operations))


def first_difference(before: Iterable[Employee], after: Iterable[Employee]) -> str | None:
    """Answers HR's question "What changed after the reorganization?" with two iterators.

    Compare `callback.first_difference`, which had to copy both departments into lists.
    Here `zip` holds one iterator for each chart and moves them forward together. The
    report stops at the first difference, so it never reads the rest of either chart.
    With `strict=True`, `zip` raises `ValueError` when one chart ends before the other.
    """
    try:
        for was, now in zip(before, after, strict=True):
            if was != now:
                return f"{was} -> {now}"
    except ValueError:
        return "the charts have different sizes"
    return None


def all_differences(before: Iterable[Employee], after: Iterable[Employee]) -> list[str]:
    """Every difference, in walk order: the same two iterators, moved to the end of both."""
    changes: list[str] = []
    try:
        for was, now in zip(before, after, strict=True):
            if was != now:
                changes.append(f"{was} -> {now}")
    except ValueError:
        changes.append("the charts have different sizes")
    return changes


def two_orders() -> None:
    """Walks one department in two orders: department by department, then level by level."""
    company = sample_company()

    print("Department by department:")
    for employee in company:  # Department.__iter__
        print(f"  {employee}")

    print("Level by level:")
    for employee in company.by_level():
        print(f"  {employee}")


def change_report() -> None:
    """HR compares two charts; the report moves one iterator in each chart, side by side."""
    company = sample_company()
    reorganized = sample_company("Zeynep", "Burak", "Ece")  # three people are new
    print(f"First change: {first_difference(company, reorganized) or 'none'}")
    print("All changes:")
    for change in all_differences(company, reorganized):
        print(f"  {change}")
