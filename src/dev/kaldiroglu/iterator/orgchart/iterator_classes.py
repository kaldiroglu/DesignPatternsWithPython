"""The two walks of `solution.Department`, written as iterator classes.

A Python developer writes the generators in `solution`. These classes are here to show
what a generator keeps for you. Each one holds its position in its own fields: the
departments still to visit, the members of the current department, and the index of the
next member. That position is what lets two walks of one department run at the same time.

GoF implementation issue 6 (iterators may have privileged access): an iterator is part of
its aggregate's design, so it reads the department's `_members` and `_units`, which no
other client reads. GoF implementation issue 7 (iterators for composites): an external
iterator over a tree must remember where it is in the tree. Here a stack does that, and
for the second order a queue.
"""

from collections import deque
from collections.abc import Sequence

from dev.kaldiroglu.iterator.orgchart.domain import Employee
from dev.kaldiroglu.iterator.orgchart.solution import Department, sample_company


class DepthFirstIterator:
    """A ConcreteIterator: members first, then each sub-department in turn.

    It copies nothing: it finds the next person only when `__next__` is called.
    """

    def __init__(self, root: Department) -> None:
        self._departments = [root]  # a stack: append and pop at the end
        self._members: Sequence[Employee] = ()
        self._position = 0

    def __iter__(self) -> DepthFirstIterator:
        return self

    def __next__(self) -> Employee:
        while self._position == len(self._members):
            if not self._departments:
                raise StopIteration
            department = self._departments.pop()
            # Push in reverse, so sub-departments come back in the order they were added.
            self._departments.extend(reversed(department._units))
            self._members, self._position = department._members, 0
        employee = self._members[self._position]
        self._position += 1
        return employee


class LevelOrderIterator:
    """A second ConcreteIterator over the same department: level by level.

    The only difference from `DepthFirstIterator` is a queue instead of a stack. The
    department did not change at all to get a second order of walking.
    """

    def __init__(self, root: Department) -> None:
        self._waiting = deque([root])  # append at the end, take from the front
        self._members: Sequence[Employee] = ()
        self._position = 0

    def __iter__(self) -> LevelOrderIterator:
        return self

    def __next__(self) -> Employee:
        while self._position == len(self._members):
            if not self._waiting:
                raise StopIteration
            department = self._waiting.popleft()
            self._waiting.extend(department._units)
            self._members, self._position = department._members, 0
        employee = self._members[self._position]
        self._position += 1
        return employee


def walk_with_classes() -> None:
    """The two walks as iterator classes give the same orders as the two generators."""
    company = sample_company()
    depth_first = list(DepthFirstIterator(company))
    level_order = list(LevelOrderIterator(company))
    print(f"With DepthFirstIterator: {', '.join(employee.name for employee in depth_first)}")
    print(f"Same order as iter(company): {'yes' if depth_first == list(company) else 'no'}")
    print(f"With LevelOrderIterator: {', '.join(employee.name for employee in level_order)}")
    print(f"Same order as company.by_level(): "
          f"{'yes' if level_order == list(company.by_level()) else 'no'}")
