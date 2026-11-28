"""Homework 2: who walks a folder tree?

Here the structure walks itself: `Folder.accept` visits the folder and then passes the
visitor to each child. Every visitor gets the walk for free and cannot get it wrong. The
cost is that every visitor gets the same walk. GoF implementation issue 2 (who is
responsible for traversing the object structure?) lists this as the first answer.

A folder is visited twice, when the walk enters it and when it leaves, so a visitor can
keep track of the depth.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


class Entry(ABC):
    """The Element: a file or a folder. It has a name and accepts a visitor."""

    name: str

    @abstractmethod
    def accept(self, visitor: EntryVisitor) -> None: ...


@dataclass(frozen=True)
class FileEntry(Entry):
    """A file with a size."""

    name: str
    size: int

    def accept(self, visitor: EntryVisitor) -> None:
        visitor.visit_file(self)


@dataclass(frozen=True)
class Folder(Entry):
    """A folder: the composite. Its `accept` does the walking."""

    name: str
    children: tuple[Entry, ...] = ()

    def accept(self, visitor: EntryVisitor) -> None:
        visitor.enter_folder(self)
        for child in self.children:
            child.accept(visitor)
        visitor.leave_folder(self)


class EntryVisitor(ABC):
    """The Visitor for a folder tree: a file, and a folder on enter and on leave."""

    @abstractmethod
    def visit_file(self, file: FileEntry) -> None: ...

    @abstractmethod
    def enter_folder(self, folder: Folder) -> None: ...

    @abstractmethod
    def leave_folder(self, folder: Folder) -> None: ...


class ListingVisitor(EntryVisitor):
    """Lists the tree with indentation. It uses enter and leave to know the depth."""

    def __init__(self) -> None:
        self._lines: list[str] = []
        self._depth = 0

    @property
    def lines(self) -> list[str]:
        """A copy of the listing, one line per entry."""
        return list(self._lines)

    def visit_file(self, file: FileEntry) -> None:
        self._lines.append(f"{'  ' * self._depth}{file.name} ({file.size})")

    def enter_folder(self, folder: Folder) -> None:
        self._lines.append(f"{'  ' * self._depth}{folder.name}/")
        self._depth += 1

    def leave_folder(self, folder: Folder) -> None:
        self._depth -= 1


class SizeVisitor(EntryVisitor):
    """Adds up the size of every file. It knows nothing about walking the tree."""

    def __init__(self) -> None:
        self.total = 0

    def visit_file(self, file: FileEntry) -> None:
        self.total += file.size

    def enter_folder(self, folder: Folder) -> None:
        pass

    def leave_folder(self, folder: Folder) -> None:
        pass


def project() -> Folder:
    """A sample tree: a project folder with three files, two of them in `src`."""
    return Folder("project", (
        FileEntry("README.md", 2),
        Folder("src", (FileEntry("main.py", 4), FileEntry("order.py", 6))),
        FileEntry("build.xml", 3),
    ))


def listing_and_size() -> None:
    """Homework 2: two visitors over one folder tree that walks itself."""
    root = project()
    listing = ListingVisitor()
    root.accept(listing)
    for line in listing.lines:
        print(line)
    size = SizeVisitor()
    root.accept(size)
    print(f"Total size: {size.total}")
