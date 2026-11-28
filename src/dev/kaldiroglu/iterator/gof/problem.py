"""Before the pattern: a list that walks itself, with the position of the walk in the list."""

from dev.kaldiroglu.iterator.gof.common import NAMES, Employee, listed


class CursorList[T]:
    """A list that keeps its own cursor.

    This is the design GoF's motivation argues against (p. 257). The four traversal
    operations, `first`, `next`, `is_done` and `current_item`, are on the list, and so is
    the cursor they move. It works for one loop. What it costs:

    - Only one walk at a time. A loop inside a loop moves the same cursor, so the outer
      loop ends after its first item.
    - A second order, backwards or every second item, means more operations and a second
      cursor on the list itself.
    """

    def __init__(self) -> None:
        self._items: list[T] = []
        self._cursor = 0  # the walk's position, stored in the list

    def append(self, item: T) -> None:
        self._items.append(item)

    def __len__(self) -> int:
        return len(self._items)

    def first(self) -> None:
        self._cursor = 0

    def next(self) -> None:
        self._cursor += 1

    def is_done(self) -> bool:
        return self._cursor >= len(self._items)

    def current_item(self) -> T:
        return self._items[self._cursor]


def pairs_with_one_cursor(employees: CursorList[Employee]) -> list[str]:
    """Pairs every employee with every other one, with a loop inside a loop on one cursor."""
    pairs: list[str] = []
    employees.first()
    while not employees.is_done():
        a = employees.current_item()
        employees.first()
        while not employees.is_done():
            pairs.append(f"{a}-{employees.current_item()}")
            employees.next()
        employees.next()
    return pairs


def pair_everyone() -> None:
    """With one cursor, pairing three employees gives 3 pairs instead of 9."""
    employees = CursorList[Employee]()
    for name in NAMES:
        employees.append(Employee(name))
    pairs = pairs_with_one_cursor(employees)
    print(f"Expected {len(employees) * len(employees)} pairs, got {len(pairs)}: {listed(pairs)}")
    print("The inner loop moved the only cursor, so the outer loop ended after Ayse.")
