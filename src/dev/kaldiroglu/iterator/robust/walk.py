"""GoF implementation issue 3 (how robust is the iterator?), with Python's own collections.

An iterator must decide what happens if its collection changes while it walks. It can fail,
ignore the change, or see it, and the caller must know which. Python's built-in collections
use more than one answer, and the collection decides which one applies:

- A `dict` fails. It raises `RuntimeError` on the next step when its size changed.
- A `list` never fails. The walk reads by index, so it sees an element added at the end.
- A copy, `list(items)`, ignores the change: the walk reads the copy.

`FailFastList` and `CopyOnWriteList` are two lists written here, each with one of the other
answers. `FailFastList` counts its changes, as `Department` in the org chart does, and its
walk compares the count on every step. `CopyOnWriteList` makes a new tuple on every change,
so a walk that started earlier reads the tuple it started with.

Each walk reads A, B and C, and the collection changes after A.
"""

from collections.abc import Callable, Iterable, Iterator, MutableSequence
from functools import partial
from operator import setitem


def listed(items: Iterable[object]) -> str:
    """The items in square brackets, separated by commas, each as `str` shows it."""
    return f"[{', '.join(map(str, items))}]"


def changed_after_first(collection: Iterable[str], change: Callable[[], object]) -> str:
    """Walks `collection`, calls `change` after the first element, and says what happened.

    The answer is "RuntimeError after [...]" if the walk failed, or "no exception, saw [...]"
    with every element the walk read.
    """
    seen: list[str] = []
    try:
        for element in collection:
            seen.append(element)
            if len(seen) == 1:
                change()
    except RuntimeError:
        return f"RuntimeError after {listed(seen)}"
    return f"no exception, saw {listed(seen)}"


class FailFastList[T](MutableSequence[T]):
    """A list whose walk fails on the next step if an element was added or removed.

    It counts its structural changes, that is insertions and deletions. Each walk remembers
    the count it started with and compares the two on every step. Replacing an element is
    not counted: the size and the positions stay the same.
    """

    def __init__(self, items: Iterable[T] = ()) -> None:
        self._items = list(items)
        self._changes = 0

    def __len__(self) -> int:
        return len(self._items)

    def __getitem__(self, index: int) -> T:
        return self._items[index]

    def __setitem__(self, index: int, value: T) -> None:
        self._items[index] = value

    def __delitem__(self, index: int) -> None:
        del self._items[index]
        self._changes += 1

    def insert(self, index: int, value: T) -> None:
        self._items.insert(index, value)
        self._changes += 1

    def __iter__(self) -> Iterator[T]:
        changes = self._changes
        for item in self._items:
            if self._changes != changes:
                raise RuntimeError("list changed size during iteration")
            yield item


class CopyOnWriteList[T](MutableSequence[T]):
    """A list that makes a new tuple on every change, so a walk reads a snapshot.

    A walk iterates the tuple the list held when the walk started. A change during the walk
    replaces the list's tuple, and the walk goes on reading the old one. Nothing is copied
    when a walk starts; each change copies instead. It suits a list that is read often and
    changed rarely.
    """

    def __init__(self, items: Iterable[T] = ()) -> None:
        self._items = tuple(items)

    def __len__(self) -> int:
        return len(self._items)

    def __getitem__(self, index: int) -> T:
        return self._items[index]

    def __setitem__(self, index: int, value: T) -> None:
        items = list(self._items)
        items[index] = value
        self._items = tuple(items)

    def __delitem__(self, index: int) -> None:
        items = list(self._items)
        del items[index]
        self._items = tuple(items)

    def insert(self, index: int, value: T) -> None:
        items = list(self._items)
        items.insert(index, value)
        self._items = tuple(items)

    def __iter__(self) -> Iterator[T]:
        return iter(self._items)


def _abc() -> dict[str, int]:
    return {"A": 1, "B": 2, "C": 3}


def change_during_the_walk() -> None:
    """What each collection's walk does when the collection changes after A."""
    print("Fails:")
    letters = _abc()
    print(f"  dict, remove C: {changed_after_first(letters, partial(letters.pop, 'C'))}")
    counted = FailFastList("ABC")
    print(f"  FailFastList, add D: {changed_after_first(counted, partial(counted.append, 'D'))}")

    print("Ignores the change:")
    snapshot = CopyOnWriteList("ABC")
    print(f"  CopyOnWriteList, add D: "
          f"{changed_after_first(snapshot, partial(snapshot.append, 'D'))}")
    original = list("ABC")
    print(f"  a copy of a list, add D: "
          f"{changed_after_first(list(original), partial(original.append, 'D'))}")

    print("Sees the change, and never fails:")
    plain = list("ABC")
    print(f"  list, add D: {changed_after_first(plain, partial(plain.append, 'D'))}")

    print("Replacing an element:")
    replaced = list("ABC")
    print(f"  list, set C to Z: "
          f"{changed_after_first(replaced, partial(setitem, replaced, 2, 'Z'))}")
    values = _abc()
    print(f"  dict, set C to 9: "
          f"{changed_after_first(values, partial(setitem, values, 'C', 9))}")
