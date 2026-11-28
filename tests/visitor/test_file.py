"""Text files and XML files: type tests in `operate`, then a visitor. The checks are random,
so these tests use a visitor that always answers the same way, or a fixed list of random
numbers.
"""

import inspect
import random
from collections.abc import Iterator
from dataclasses import dataclass

import pytest
from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.visitor.file import problem
from dev.kaldiroglu.visitor.file.solution import (
    AccessVisitor,
    File,
    FileVisitor,
    TextFile,
    Visitor,
    XMLFile,
    access,
    three_files,
)


@dataclass(frozen=True)
class Fixed(Visitor):
    """A visitor with a fixed answer for each kind of file."""

    text: bool
    xml: bool

    def visit_text_file(self, file: TextFile) -> bool:
        return self.text

    def visit_xml_file(self, file: XMLFile) -> bool:
        return self.xml


def _methods_of(owner: type) -> set[str]:
    return {name for name, member in vars(owner).items()
            if inspect.isfunction(member) and not name.startswith("__")}


def _random_numbers(monkeypatch: pytest.MonkeyPatch, numbers: list[float]) -> None:
    """Makes `random.random()` return these numbers, in this order."""
    supply: Iterator[float] = iter(numbers)
    monkeypatch.setattr(random, "random", lambda: next(supply))


def test_accept_returns_the_visitors_answer() -> None:
    """each file calls the visit method for its own class and returns its answer"""
    text: File = TextFile("a.txt")
    xml: File = XMLFile("b.xml")

    assert text.accept(Fixed(True, False))
    assert not xml.accept(Fixed(True, False))
    assert not text.accept(Fixed(False, True))
    assert xml.accept(Fixed(False, True))


def test_read_only_when_allowed() -> None:
    """a file is read only when the visitor says it may be"""
    text = TextFile("a.txt")

    def check() -> None:
        text.open()
        if text.accept(Fixed(False, False)):
            text.read()
        text.close()

    assert by(check) == ["", "Opening the file: a.txt", "Closing the file: a.txt"]


def test_the_checks_moved_to_the_visitor() -> None:
    """with the visitor, check_format and validate are no longer methods of the file classes"""
    for file in (TextFile, XMLFile):
        assert not hasattr(file, "check_format"), file.__name__
        assert not hasattr(file, "validate"), file.__name__
    assert len(Visitor.__abstractmethods__) == 2
    assert _methods_of(FileVisitor) == {"visit_text_file", "visit_xml_file"}


def test_a_second_visitor() -> None:
    """a second visitor adds a second operation: a user reads the text file, and not the XML
    file
    """
    assert by(access) == [
        "", "Opening the file: Notes.txt",
        "Anyone may read the file: Notes.txt",
        "Reading the file: Notes.txt", "Closing the file: Notes.txt",
        "", "Pay.xml is opened.",
        "Only an admin may read the file: Pay.xml",
        "Pay.xml is closed.",
    ]
    assert XMLFile("Pay.xml").accept(AccessVisitor(admin=True))


def test_type_tests_and_casts() -> None:
    """operate tests the type and casts, and the visitor does not"""
    operator = tidy_code_of(problem.operate)
    assert "isinstance(file,XMLFile)" in operator
    assert "cast(TextFile,file)" in operator

    visitor = tidy_code_of(FileVisitor)
    assert "isinstance(" not in visitor
    assert "cast(" not in visitor


def test_a_third_kind_of_file_fails() -> None:
    """operate casts every file that is not XML to a text file, so a third kind of file
    fails: it has no check_format
    """
    class PdfFile(problem.File):
        def open(self) -> None:
            pass

        def read(self) -> None:
            pass

        def close(self) -> None:
            pass

    # The else branch has no type test. `cast` does not check anything when the program runs.
    with pytest.raises(AttributeError, match="check_format"):
        problem.operate([PdfFile("Report.pdf")])


def test_the_visitor_needs_a_public_name() -> None:
    """the visitor works from outside, so the file's name became public"""
    assert TextFile("a.txt").name == "a.txt", "solution: FileVisitor prints file.name"
    before = vars(problem.TextFile("a.txt"))
    assert list(before) == ["_name"], "problem: the checks are inside the classes"
    assert "file.name" in tidy_code_of(FileVisitor)


def test_four_times_in_five() -> None:
    """the checks pass four times in five: both visit methods compare a random number with
    0.80
    """
    assert count_of(tidy_code_of(FileVisitor), "random.random()<0.80") == 2


NUMBERS = [0.1, 0.7, 0.9, 0.5, 0.85, 0.2]
"""Three choices of file (below 0.5 is XML), then three checks (below 0.80 passes)."""

THREE_FILES = [
    "", "File-0.xml is opened.", "File-0.xml is being validated.",
    "It is a valid XML file", "File-0.xml is read.", "File-0.xml is closed.",
    "", "Opening the file: File-1.txt", "Checking the format of the file: File-1.txt",
    "It is not a formatted TXT file", "Closing the file: File-1.txt",
    "", "Opening the file: File-2.txt", "Checking the format of the file: File-2.txt",
    "It is a formatted TXT file", "Reading the file: File-2.txt",
    "Closing the file: File-2.txt",
]
"""What both runs print for NUMBERS: an XML file that passes, a text file that fails, and a
text file that passes."""


def test_problem_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """the file-problem run, with fixed random numbers"""
    _random_numbers(monkeypatch, NUMBERS)

    assert by(problem.three_files) == THREE_FILES


def test_solution_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """the file-solution run, with the same random numbers, prints the same lines"""
    _random_numbers(monkeypatch, NUMBERS)

    assert by(three_files) == THREE_FILES
