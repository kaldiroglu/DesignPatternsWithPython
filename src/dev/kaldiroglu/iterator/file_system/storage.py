"""A small file system: files, shortcuts, aliases and directories, and a directory iterator.

GoF roles: `Directory` is the Aggregate, and `DirectoryIterator` is the ConcreteIterator.
The Iterator interface is the iterator protocol of the language, so a `for` loop walks a
directory.
"""

from copy import copy as shallow_copy
from typing import Protocol, Self, runtime_checkable


@runtime_checkable
class Storage(Protocol):
    """What every element of the file system can do."""

    def rename(self, new_name: str) -> None: ...

    def save(self) -> None: ...

    def delete(self) -> None: ...

    def copy(self) -> Self: ...

    def move(self, target: Directory) -> None: ...


class StorageElement:
    """The base class of every element: a name and the directory it is in.

    An element made with a parent adds itself to that directory.
    """

    is_directory = False

    def __init__(self, name: str, parent: Directory | None = None) -> None:
        self.name = name
        self.parent = parent
        if parent is not None:
            parent.add(self)

    def rename(self, new_name: str) -> None:
        self.name = new_name

    def save(self) -> None:
        print("Saving the element.")

    def delete(self) -> None:
        """Takes the element out of its directory. An element in no directory stays as it is."""
        if self.parent is not None:
            self.parent.remove(self)
        self.parent = None

    def copy(self) -> Self:
        """A copy in no directory, until it is added to one."""
        copied = shallow_copy(self)
        copied.parent = None
        return copied

    def move(self, target: Directory) -> None:
        """Takes the element out of its directory and adds it to `target`."""
        self.delete()
        self.parent = target
        target.add(self)

    def __str__(self) -> str:
        return self.name


class File(StorageElement):
    """A file."""


class ShortCut(StorageElement):
    """A shortcut to another element."""


class Alias(StorageElement):
    """An alias of another element."""


class Directory(StorageElement):
    """The Aggregate: a directory holds elements, and gives out an iterator to list them.

    Its list is private. Only `DirectoryIterator`, in this module, reads `_elements`.
    """

    is_directory = True

    def __init__(self, name: str, parent: Directory | None = None) -> None:
        self._elements: list[StorageElement] = []
        super().__init__(name, parent)

    def copy(self) -> Self:
        """A copy with its own copies of the elements, in no directory until it is added to one."""
        copied = super().copy()
        copied._elements = []
        for element in self._elements:
            element_copy = element.copy()
            element_copy.parent = copied
            copied.add(element_copy)
        return copied

    def add(self, element: StorageElement) -> None:
        self._elements.append(element)

    def remove(self, element: StorageElement) -> None:
        self._elements.remove(element)

    def print_list(self) -> None:
        """Prints the directory's name, then one line for each element, marking directories."""
        print(f"\nList of the directory: {self.name}")
        for element in self:
            print(f"{element.name:<20} {'dir':>10}" if element.is_directory else element.name)

    def __iter__(self) -> DirectoryIterator:
        return DirectoryIterator(self)


class DirectoryIterator:
    """The ConcreteIterator: walks a directory's own elements, one at a time.

    A folder inside the directory is one element. The files inside that folder are not
    visited. The iterator keeps its position, the index of the next element, in its own
    field, so two walks of one directory do not disturb each other.
    """

    def __init__(self, directory: Directory) -> None:
        self._directory = directory
        self._position = 0

    def __iter__(self) -> DirectoryIterator:
        return self

    def __next__(self) -> StorageElement:
        elements = self._directory._elements
        if self._position >= len(elements):
            raise StopIteration
        element = elements[self._position]
        self._position += 1
        return element


def list_two_directories() -> None:
    """Lists an empty home directory, then walks the Dev directory and the Reports directory."""
    user_dir = Directory("/Users/akin")
    user_dir.print_list()

    dev_dir = Directory("Dev", user_dir)  # /Users/akin/Dev
    File("Readme.txt", dev_dir)
    File("Report.docs", dev_dir)
    File("Selam.py", dev_dir)

    report_dir = Directory("Reports", dev_dir)  # /Users/akin/Dev/Reports
    File("ImportantReport.docs", report_dir)
    File("SelamTest.py", report_dir)

    print("\nIterating")
    for element in dev_dir:
        print(element)

    print("\nIterating")
    for element in report_dir:
        print(element)
