"""With the pattern: each file accepts a visitor, and the checks are in the visitor.

`FileVisitor` checks a text file's format and validates an XML file. There are no type
tests and no casts: `TextFile.accept` calls `visit_text_file`, and `XMLFile.accept` calls
`visit_xml_file`. `AccessVisitor` is a second operation on the same files, and no file
class changes for it.

The visitor works from outside the file, so the file's name is now public: GoF
consequence 6 (breaking encapsulation).

The checks pass four times in five, chosen with `random.random()`, so the run of
`FileVisitor` prints something different each time.
"""

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass


class File(ABC):
    """The Element: a file that can be opened, read and closed, and that accepts a visitor."""

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def accept(self, visitor: Visitor) -> bool:
        """Asks the visitor whether this file may be read."""

    @abstractmethod
    def open(self) -> None: ...

    @abstractmethod
    def read(self) -> None: ...

    @abstractmethod
    def close(self) -> None: ...


class TextFile(File):
    """A ConcreteElement: a text file."""

    def open(self) -> None:
        print(f"\nOpening the file: {self.name}")

    def read(self) -> None:
        print(f"Reading the file: {self.name}")

    def close(self) -> None:
        print(f"Closing the file: {self.name}")

    def accept(self, visitor: Visitor) -> bool:
        return visitor.visit_text_file(self)


class XMLFile(File):
    """A ConcreteElement: an XML file."""

    def open(self) -> None:
        print()
        print(f"{self.name} is opened.")

    def read(self) -> None:
        print(f"{self.name} is read.")

    def close(self) -> None:
        print(f"{self.name} is closed.")

    def accept(self, visitor: Visitor) -> bool:
        return visitor.visit_xml_file(self)


class Visitor(ABC):
    """The Visitor: one check for each kind of file. Each says whether the file may be read."""

    @abstractmethod
    def visit_text_file(self, file: TextFile) -> bool: ...

    @abstractmethod
    def visit_xml_file(self, file: XMLFile) -> bool: ...


class FileVisitor(Visitor):
    """A ConcreteVisitor: checks a text file's format and validates an XML file."""

    def visit_text_file(self, file: TextFile) -> bool:
        print(f"Checking the format of the file: {file.name}")
        if random.random() < 0.80:
            print("It is a formatted TXT file")
            return True
        print("It is not a formatted TXT file")
        return False

    def visit_xml_file(self, file: XMLFile) -> bool:
        print(f"{file.name} is being validated.")
        if random.random() < 0.80:
            print("It is a valid XML file")
            return True
        print("It is not a valid XML file")
        return False


@dataclass(frozen=True)
class AccessVisitor(Visitor):
    """A second ConcreteVisitor: anyone may read a text file, and only an admin an XML file."""

    admin: bool

    def visit_text_file(self, file: TextFile) -> bool:
        print(f"Anyone may read the file: {file.name}")
        return True

    def visit_xml_file(self, file: XMLFile) -> bool:
        who = "An admin may" if self.admin else "Only an admin may"
        print(f"{who} read the file: {file.name}")
        return self.admin


def check_and_read(files: list[File], visitor: Visitor) -> None:
    """Opens each file, reads it if the visitor allows it, and closes it."""
    for file in files:
        file.open()
        if file.accept(visitor):
            file.read()
        file.close()


def random_files() -> list[File]:
    """Three files, each an XML file or a text file at random."""
    return [XMLFile(f"File-{i}.xml") if random.random() < 0.5 else TextFile(f"File-{i}.txt")
            for i in range(3)]


def three_files() -> None:
    """With the pattern: three random files, checked by a visitor."""
    check_and_read(random_files(), FileVisitor())


def access() -> None:
    """A second visitor on the same files: a user reads the text file and not the XML file."""
    check_and_read([TextFile("Notes.txt"), XMLFile("Pay.xml")], AccessVisitor(admin=False))
