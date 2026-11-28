"""Before the pattern: each file class has its own check, and `operate` tests the type of
each file to know which check to call.

`operate` asks one question, "is it an XML file?". Every other file is cast to a text file.
`typing.cast` only tells a type checker what the type is; Python does not check it when
the program runs. So a third kind of file, which has no `check_format`, fails with
`AttributeError`.

The checks pass four times in five, chosen with `random.random()`, so a run prints
something different each time.
"""

import random
from abc import ABC, abstractmethod
from collections.abc import Iterable
from typing import cast


class File(ABC):
    """A file that can be opened, read and closed. Its name is for the class's own use."""

    def __init__(self, name: str) -> None:
        self._name = name

    @abstractmethod
    def open(self) -> None: ...

    @abstractmethod
    def read(self) -> None: ...

    @abstractmethod
    def close(self) -> None: ...


class TextFile(File):
    """A text file, which checks its own format."""

    def open(self) -> None:
        print(f"\nOpening the file: {self._name}")

    def read(self) -> None:
        print(f"Reading the file: {self._name}")

    def close(self) -> None:
        print(f"Closing the file: {self._name}")

    def check_format(self) -> bool:
        print(f"Checking the format of the file: {self._name}")
        if random.random() < 0.80:
            print("It is a formatted TXT file")
            return True
        print("It is not a formatted TXT file")
        return False


class XMLFile(File):
    """An XML file, which validates itself."""

    def open(self) -> None:
        print()
        print(f"{self._name} is opened.")

    def read(self) -> None:
        print(f"{self._name} is read.")

    def close(self) -> None:
        print(f"{self._name} is closed.")

    def validate(self) -> bool:
        print(f"{self._name} is being validated.")
        if random.random() < 0.80:
            print("It is a valid XML file")
            return True
        print("It is not a valid XML file")
        return False


def operate(files: Iterable[File]) -> None:
    """Opens each file, checks it, reads it if the check passes, and closes it."""
    for file in files:
        file.open()
        if isinstance(file, XMLFile):
            if file.validate():
                file.read()
        else:
            text_file = cast(TextFile, file)
            if text_file.check_format():
                text_file.read()
        file.close()


def random_files() -> list[File]:
    """Three files, each an XML file or a text file at random."""
    return [XMLFile(f"File-{i}.xml") if random.random() < 0.5 else TextFile(f"File-{i}.txt")
            for i in range(3)]


def three_files() -> None:
    """Before the pattern: three random files, checked by a function that tests their type."""
    operate(random_files())
