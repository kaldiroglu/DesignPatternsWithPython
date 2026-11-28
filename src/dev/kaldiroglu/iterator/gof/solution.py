"""GoF's sample code: iterators, two kinds of list, a client, and an internal iterator.

GoF roles: `Iterator` is the Iterator; `ListIterator`, `ReverseListIterator` and
`ChainListIterator` are ConcreteIterators; `AbstractList` is the Aggregate; `List` and
`ChainList` are ConcreteAggregates; `print_employees` is the client. GoF's internal
iterator, `ListTraverser`, is in `traverser`.

This module keeps GoF's four operations on purpose, because they show each part of a walk
by name. The iterator protocol of the language does the same job with one method:
`__next__` returns the current item and moves on, and it raises `StopIteration` where GoF
ask `is_done()`. Starting again, GoF's `first()`, means asking the list for a new
iterator. The org chart example shows that form.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.iterator.gof.common import NAMES, Employee, listed


@runtime_checkable
class Iterator[T](Protocol):
    """The Iterator, with GoF's four operations.

    The position of the walk lives in the iterator, not in the list. So any number of
    iterators can walk the same list at the same time.
    """

    def first(self) -> None: ...

    def next(self) -> None: ...

    def is_done(self) -> bool: ...

    def current_item(self) -> T: ...


class AbstractList[T](ABC):
    """The Aggregate: GoF's `AbstractList`.

    `create_iterator()` is a factory method. Each kind of list creates the iterator that
    knows its own structure, so a client that holds an `AbstractList` can walk an array or
    a chain of nodes with the same code. GoF call this polymorphic iteration.
    """

    @abstractmethod
    def create_iterator(self) -> Iterator[T]: ...

    @abstractmethod
    def __len__(self) -> int: ...

    @abstractmethod
    def append(self, item: T) -> None: ...


class List[T](AbstractList[T]):
    """A ConcreteAggregate stored in an array: GoF's `List`.

    It has no traversal operations and no cursor. Compare `problem.CursorList`.
    """

    def __init__(self) -> None:
        self._items: list[T] = []

    def append(self, item: T) -> None:
        self._items.append(item)

    def __len__(self) -> int:
        return len(self._items)

    def __getitem__(self, index: int) -> T:
        if not 0 <= index < len(self._items):
            raise IndexError(f"no item at {index}")
        return self._items[index]

    def create_iterator(self) -> Iterator[T]:
        return ListIterator(self)


@dataclass
class _Node[T]:
    item: T
    following: _Node[T] | None = None


class ChainList[T](AbstractList[T]):
    """A second ConcreteAggregate, stored as a chain of nodes.

    GoF use a skip list here. Any structure that is not an array makes the same point: it
    cannot be walked by index cheaply, so it creates its own kind of iterator, one that
    follows the links. A client that walks an `AbstractList` does not see the difference.
    """

    def __init__(self) -> None:
        self._head: _Node[T] | None = None
        self._tail: _Node[T] | None = None
        self._count = 0

    def append(self, item: T) -> None:
        node = _Node(item)
        if self._tail is None:
            self._head = node
        else:
            self._tail.following = node
        self._tail = node
        self._count += 1

    def __len__(self) -> int:
        return self._count

    def create_iterator(self) -> Iterator[T]:
        return ChainListIterator(self)


class ListIterator[T]:
    """A ConcreteIterator for `List`: front to back, by index."""

    def __init__(self, items: List[T]) -> None:
        self._list = items
        self._current = 0

    def first(self) -> None:
        self._current = 0

    def next(self) -> None:
        self._current += 1

    def is_done(self) -> bool:
        return self._current >= len(self._list)

    def current_item(self) -> T:
        if self.is_done():
            raise IndexError("the walk is over")
        return self._list[self._current]


class ReverseListIterator[T]:
    """A second ConcreteIterator for the same `List`: back to front.

    GoF's `ReverseListIterator`. The list did not change to get a second order.
    """

    def __init__(self, items: List[T]) -> None:
        self._list = items
        self._current = 0

    def first(self) -> None:
        self._current = len(self._list) - 1

    def next(self) -> None:
        self._current -= 1

    def is_done(self) -> bool:
        return self._current < 0

    def current_item(self) -> T:
        if self.is_done():
            raise IndexError("the walk is over")
        return self._list[self._current]


class ChainListIterator[T]:
    """A ConcreteIterator for `ChainList`: it follows the links.

    It reads the list's nodes, which no client can see. GoF implementation issue 6
    (iterators may have privileged access): an iterator is part of its list's design, so it
    may know things the public interface does not show. Here that is the list's `_head`.
    """

    def __init__(self, chain: ChainList[T]) -> None:
        self._chain = chain
        self._current: _Node[T] | None = None

    def first(self) -> None:
        self._current = self._chain._head

    def next(self) -> None:
        if self._current is not None:
            self._current = self._current.following

    def is_done(self) -> bool:
        return self._current is None

    def current_item(self) -> T:
        if self._current is None:
            raise IndexError("the walk is over")
        return self._current.item


def print_employees(employees: Iterator[Employee]) -> list[str]:
    """GoF's `PrintEmployees`: a client written against the `Iterator` protocol.

    It works with a `ListIterator`, a `ReverseListIterator` or a `ChainListIterator`, and
    does not know which one it has. It returns the printed lines instead of printing them,
    so a caller can check them.
    """
    lines: list[str] = []
    employees.first()
    while not employees.is_done():
        lines.append(employees.current_item().name)
        employees.next()
    return lines


def sample_list() -> List[Employee]:
    """The three employees, in a list stored in an array."""
    employees = List[Employee]()
    for name in NAMES:
        employees.append(Employee(name))
    return employees


def sample_chain() -> ChainList[Employee]:
    """The same three employees, in a chain list."""
    employees = ChainList[Employee]()
    for name in NAMES:
        employees.append(Employee(name))
    return employees


def two_iterators() -> None:
    """Pairs every employee with every other one: a loop inside a loop, with two iterators."""
    employees = sample_list()
    pairs: list[str] = []
    outer = employees.create_iterator()
    outer.first()
    while not outer.is_done():
        inner = employees.create_iterator()
        inner.first()
        while not inner.is_done():
            pairs.append(f"{outer.current_item()}-{inner.current_item()}")
            inner.next()
        outer.next()
    print(f"Two iterators, {len(pairs)} pairs: {listed(pairs)}")


def polymorphic_iteration() -> None:
    """One client walks a list backwards and walks a chain list; it knows only the Iterator protocol."""
    print(f"Backward: {listed(print_employees(ReverseListIterator(sample_list())))}")
    print(f"Chain list: {listed(print_employees(sample_chain().create_iterator()))}")
