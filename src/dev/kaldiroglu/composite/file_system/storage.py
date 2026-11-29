"""A file system as a Composite: files, links and directories that hold more of them.

| GoF role  | Class                                              |
|-----------|----------------------------------------------------|
| Component | `Storage`, a protocol                              |
| Leaf      | `File`, and the links `Alias` and `ShortCut`       |
| Composite | `Directory`, which also has `StorageContainer`     |
| Client    | `DiskReport`, in `disk_report`                     |

`Storage` names what every element can do and has no state, so it is a protocol.
`StorageElement` is the base the elements inherit their name, parent and modification time
from, and the answers of a leaf; it is not the Component.

The roll-ups (`size`, `count`, `last_modified`, `largest`, `find`, `find_all` and `render`)
each ask one element a question and get the answer for the whole subtree below it. They are
the operations a real file system does not branch on either: `du`, `find` and `ls -lt`
treat a file and a directory alike. `rename`, `save`, `delete`, `copy` and `move` act on one
element and add nothing up; they are on the Component because every element needs them.

Child management is in `StorageContainer`, not in `Storage`: the safe side of GoF
implementation issue 4 (declaring the child management operations), p. 167. A file has no
`add`, so a type checker refuses to give it children. The price is that code that builds a
tree must know it holds a `Directory`.

The elements themselves are in `elements`.
"""

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Protocol, runtime_checkable

if TYPE_CHECKING:
    from dev.kaldiroglu.composite.file_system.elements import Directory

EPOCH = datetime(1970, 1, 1, tzinfo=UTC)


@runtime_checkable
class Storage(Protocol):
    """The Component: what a file, a link and a directory can all do."""

    @property
    def name(self) -> str: ...

    def rename(self, new_name: str) -> None: ...

    def save(self) -> None: ...

    def delete(self) -> None:
        """Takes this element out of its parent. Harmless on a root."""
        ...

    def copy(self) -> Storage:
        """A deep copy, with no parent."""
        ...

    def move(self, target: Directory) -> None:
        """Moves this element into `target`, out of its old parent."""
        ...

    @property
    def size(self) -> int:
        """Bytes, for the whole subtree: a sum."""
        ...

    @property
    def count(self) -> int:
        """Elements in the whole subtree, this one included: a sum, and a file is one."""
        ...

    @property
    def last_modified(self) -> datetime:
        """The newest change anywhere below, this element included: a maximum, so adding
        up is not the only way to roll up. A file manager shows a folder's date this way."""
        ...

    @property
    def largest(self) -> Storage | None:
        """The biggest leaf in the subtree: the answer is an element, not a number. `None`
        only for an empty directory."""
        ...

    def find(self, wanted: str) -> Storage | None:
        """The first element with that name, this one included, at any depth."""
        ...

    def find_all(self, test: Callable[[Storage], bool]) -> tuple[Storage, ...]:
        """Every element in the subtree that passes `test`, depth first."""
        ...

    def render(self, indent: str = "") -> str:
        """This element and everything under it, as text."""
        ...


@runtime_checkable
class StorageContainer(Protocol):
    """Child management, kept off `Storage` on purpose."""

    def add(self, element: StorageElement) -> None: ...

    def remove(self, element: StorageElement) -> None: ...

    @property
    def elements(self) -> tuple[StorageElement, ...]: ...

    def walk(self) -> Iterator[StorageElement]:
        """Every element of the subtree, depth first, not only the children."""
        ...


class StorageElement(ABC):
    """What every element in a directory shares: its name, its parent and when it changed,
    and the answers of a leaf, which `Directory` overrides.

    `parent` is a `Directory`, not a `Storage`, because only a directory can hold anything.
    The constructor adds the element to its parent as its last step, so a subclass sets its
    own attributes before it calls `super().__init__`, and the parent never holds an element
    that is half made.
    """

    def __init__(self, name: str, parent: Directory | None) -> None:
        self._name = name
        self._parent = parent
        self._modified = EPOCH
        if parent is not None:
            parent.add(self)

    @property
    def name(self) -> str:
        return self._name

    def rename(self, new_name: str) -> None:
        self._name = new_name

    def save(self) -> None:
        print(f"Saving {self._name}")

    def delete(self) -> None:
        if self._parent is not None:
            self._parent.remove(self)
            self._parent = None

    def move(self, target: Directory) -> None:
        """Both halves in one place: leave the old parent, then join the new one. Doing only
        one of them leaves an element that thinks it lives where it does not, or an element
        in two directories at once."""
        if target is self:
            raise ValueError("an element cannot be moved into itself")
        target._check_can_hold(self)  # before anything changes
        if self._parent is not None:
            self._parent.remove(self)
        self._parent = target
        target.add(self)

    @abstractmethod
    def copy(self) -> StorageElement:
        """A deep copy, with no parent."""

    @property
    @abstractmethod
    def size(self) -> int: ...

    @abstractmethod
    def render(self, indent: str = "") -> str: ...

    @property
    def last_modified(self) -> datetime:
        """When this element itself last changed. A directory takes the newest below it."""
        return self._modified

    def touch(self, when: datetime) -> None:
        """Records a change time. It tells nobody: a directory asks its children instead."""
        self._modified = when

    @property
    def count(self) -> int:
        """A leaf is one element."""
        return 1

    @property
    def largest(self) -> Storage | None:
        """A leaf is its own largest."""
        return self

    def find(self, wanted: str) -> Storage | None:
        return self if self._name == wanted else None

    def find_all(self, test: Callable[[Storage], bool]) -> tuple[Storage, ...]:
        return (self,) if test(self) else ()

    @property
    def parent(self) -> Directory | None:
        return self._parent

    @property
    def path(self) -> str:
        """The path from the root down to this element."""
        return self._name if self._parent is None else f"{self._parent.path}/{self._name}"

    def __str__(self) -> str:
        return self._name
