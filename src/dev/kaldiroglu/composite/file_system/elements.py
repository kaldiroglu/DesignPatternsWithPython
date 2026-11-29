"""The elements of the file system: the leaves `File`, `Alias` and `ShortCut`, and the
Composite, `Directory`.

`Directory` keeps its total size and clears it when anything below changes: GoF
implementation issue 7 (caching to improve performance), p. 169, "the Composite class can
cache traversal or search information about its children". The clearing goes up through the
parents, so the parent reference is what makes the cache work.
"""

from collections.abc import Callable, Iterator
from datetime import datetime
from typing import ClassVar

from dev.kaldiroglu.composite.file_system.storage import Storage, StorageElement


class File(StorageElement):
    """A Leaf: a file has bytes and no children, and answers for itself."""

    def __init__(self, name: str, parent: Directory | None, size: int = 1024) -> None:
        self._bytes = size
        super().__init__(name, parent)

    @property
    def size(self) -> int:
        return self._bytes

    def copy(self) -> File:
        return File(self.name, None, self._bytes)

    def render(self, indent: str = "") -> str:
        return f"{indent}{self.name}  ({self._bytes} bytes)"


class Link(StorageElement):
    """A Leaf that points at another element.

    A link costs its own 64 bytes, not the size of its target, because the target is counted
    where it lives. Any other answer makes `size` on a root count the target twice.
    """

    LINK_BYTES = 64

    def __init__(self, name: str, parent: Directory | None, target: Storage) -> None:
        self.target = target
        super().__init__(name, parent)

    @property
    def size(self) -> int:
        return self.LINK_BYTES

    def render(self, indent: str = "") -> str:
        return f"{indent}{self.name}  -> {self.target.name}"


class Alias(Link):
    """A Leaf: the macOS name for a link that still works after its target moves."""

    def copy(self) -> Alias:
        return Alias(self.name, None, self.target)


class ShortCut(Link):
    """A Leaf: the Windows name for the same idea, found by path rather than by identity."""

    def copy(self) -> ShortCut:
        return ShortCut(self.name, None, self.target)


class Directory(StorageElement):
    """The Composite: a directory is storage, and it holds storage.

    Each operation does the directory's own part, then asks the children for theirs. The
    walk through the tree is written here, once.
    """

    DIRECTORY_BYTES = 256

    recomputations: ClassVar[int] = 0
    """How many times any directory has worked out its total. A test sets it back to 0."""

    def __init__(self, name: str, parent: Directory | None = None) -> None:
        self._elements: list[StorageElement] = []
        self._cached_size: int | None = None
        super().__init__(name, parent)

    @property
    def size(self) -> int:
        """One call, one number, at any depth, and no client writes a loop."""
        if self._cached_size is None:
            Directory.recomputations += 1
            self._cached_size = self.DIRECTORY_BYTES + sum(e.size for e in self._elements)
        return self._cached_size

    def _invalidate(self) -> None:
        """Clears this directory's total, and every ancestor's.

        Upward, because a change makes the totals above it wrong and nothing below it. A
        directory whose total is already cleared stops, because its ancestors are cleared
        too.
        """
        if self._cached_size is None:
            return
        self._cached_size = None
        if self.parent is not None:
            self.parent._invalidate()

    def copy(self) -> Directory:
        """A deep copy: the directory and everything under it, with no parent."""
        duplicate = Directory(self.name)
        for element in self._elements:
            duplicate.add(element.copy())
        return duplicate

    def render(self, indent: str = "") -> str:
        """Each element renders itself, and this method does not ask what kind it is."""
        return "\n".join([f"{indent}{self.name}/",
                          *(element.render(indent + "    ") for element in self._elements)])

    @property
    def last_modified(self) -> datetime:
        """The newest change in the subtree: a maximum, not a sum."""
        return max([super().last_modified, *(e.last_modified for e in self._elements)])

    @property
    def count(self) -> int:
        """This directory, and everything below it."""
        return 1 + sum(element.count for element in self._elements)

    @property
    def largest(self) -> Storage | None:
        """The biggest leaf below. A directory cannot answer this for itself: it asks each
        child and keeps the best answer."""
        found = (largest for element in self._elements
                 if (largest := element.largest) is not None)
        return max(found, key=lambda storage: storage.size, default=None)

    def find(self, wanted: str) -> Storage | None:
        if self.name == wanted:
            return self
        return next((found for element in self._elements
                     if (found := element.find(wanted)) is not None), None)

    def find_all(self, test: Callable[[Storage], bool]) -> tuple[Storage, ...]:
        mine: tuple[Storage, ...] = (self,) if test(self) else ()
        return mine + tuple(found for element in self._elements
                            for found in element.find_all(test))

    def list_tree(self) -> None:
        print(self.render())

    # Child management: here, on the Composite, and not on Storage.

    def add(self, element: StorageElement) -> None:
        """Adds `element`, and takes it out of the directory it was in: an element lives in
        one directory. Raises `ValueError` for this directory or one of its ancestors."""
        self._check_can_hold(element)
        if element in self._elements:
            return
        self._elements.append(element)
        old_parent = element.parent
        if old_parent is not None and old_parent is not self:
            old_parent.remove(element)
        element._parent = self
        self._invalidate()

    def _check_can_hold(self, element: StorageElement) -> None:
        """Refuses this directory or one of its ancestors. Moving a directory into its own
        subtree cuts it off from the root, and `size` and `path` would never end."""
        directory: Directory | None = self
        while directory is not None:
            if directory is element:
                raise ValueError("a directory cannot contain itself")
            directory = directory.parent

    def remove(self, element: StorageElement) -> None:
        if element in self._elements:
            self._elements.remove(element)
            self._invalidate()

    @property
    def elements(self) -> tuple[StorageElement, ...]:
        return tuple(self._elements)

    def __iter__(self) -> Iterator[StorageElement]:
        return iter(self.elements)

    def __len__(self) -> int:
        return len(self._elements)

    def walk(self) -> Iterator[StorageElement]:
        """Every element below this directory, depth first, in the order they were added.

        A directory inside is not one item but everything under it, and the reason for an
        iterator is to reach the whole tree without the caller writing the recursion.
        """
        for element in tuple(self._elements):
            yield element
            if isinstance(element, Directory):
                yield from element.walk()
