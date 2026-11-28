"""Homework 2: an old cursor behind the iterator protocol, and the operation it cannot do.

The Target is the iterator protocol itself: `__iter__` returns the iterator, and
`__next__` returns the next item or raises `StopIteration`. Once a cursor is adapted, a
`for` loop, `list()`, `zip()` and every other tool that takes an iterable can read it.

The cursor's two methods, `has_more_elements` and `next_element`, become one: `__next__`
asks whether more remain, then fetches. When none remain it raises `StopIteration`, not the
cursor's own `IndexError`: the target's rules win, and that is half of what an adapter is
for.

Code that walks a collection sometimes removes the item it is on. A cursor has no notion of
removal, and no translation can make one. So `remove` raises `TypeError`, as Python does
for an operation an object does not support, with a message that says why. Doing nothing
would be worse: the caller would believe the item was removed.
"""

from collections.abc import Iterable
from typing import Protocol, Self, runtime_checkable


@runtime_checkable
class Cursor[T](Protocol):
    """The Adaptee: a cursor from an old collection library. Ask whether more items remain,
    then fetch the next one."""

    def has_more_elements(self) -> bool: ...

    def next_element(self) -> T: ...


class ArrayCursor[T]:
    """A cursor over a fixed sequence of items."""

    def __init__(self, items: Iterable[T]) -> None:
        self._items = tuple(items)
        self._position = 0

    def has_more_elements(self) -> bool:
        return self._position < len(self._items)

    def next_element(self) -> T:
        if not self.has_more_elements():
            raise IndexError("the cursor is exhausted")
        item = self._items[self._position]
        self._position += 1
        return item


class CursorIteratorAdapter[T]:
    """The Adapter: a cursor, used as an iterator."""

    def __init__(self, cursor: Cursor[T]) -> None:
        self._cursor = cursor

    def __iter__(self) -> Self:
        return self

    def __next__(self) -> T:
        if not self._cursor.has_more_elements():
            raise StopIteration
        return self._cursor.next_element()

    def remove(self) -> None:
        """The one operation that cannot be adapted. It says so, and does not pretend."""
        raise TypeError("a Cursor cannot remove: the adaptee has no such operation")


def read_a_cursor() -> None:
    """An old cursor read as an iterator, in a loop, and the operation that does not fit."""
    names = ["Ayse", "Bora", "Cem"]

    collected = list(CursorIteratorAdapter(ArrayCursor(names)))
    print(f"read through Iterator: [{', '.join(collected)}]")

    # Every tool that takes an iterable now works on an old cursor.
    print("for-each over the adaptee: ", end="")
    for name in CursorIteratorAdapter(ArrayCursor(names)):
        print(f"{name} ", end="")
    print()

    print("\n-- the operation that cannot be adapted --")
    try:
        CursorIteratorAdapter(ArrayCursor(["x"])).remove()
    except TypeError as error:
        print(f"  {error}")

    print("""
The cursor's two methods mapped onto one. remove had nothing to map onto,
and the honest answer is to throw rather than to do nothing quietly.

GoF consequence 1 (how much adapting does Adapter do?), p. 142: the amount
of work an adapter does depends on how similar the Target interface is
to the Adaptee's.""")
