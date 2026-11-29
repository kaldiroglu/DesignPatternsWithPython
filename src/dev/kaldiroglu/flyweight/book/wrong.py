"""The book example as it was first written: a factory, a character, lines and pages, and
nothing shared.

These classes are kept as written, because what is wrong with them is the lesson. Each
fault below is what the pattern exists to prevent. All five are checked by the tests in
`tests/flyweight/test_book.py`, so that a fix lands in `correct` and not here.

1. The factory shares nothing. `BookFactory.create_character` creates a new `Character`
   for every request, so a page of a thousand letters holds a thousand objects. Its `_as`
   list, perhaps meant to be the pool, is never read or written. A FlyweightFactory that
   always creates a new object is only a constructor with extra steps.
2. The flyweight stores extrinsic state. `Character` has `line` and `position`, and
   `Line.add` writes them. A comment in the class calls them extrinsic, and the class
   stores them anyway, which makes sharing impossible. Add a pool to fault 1 without
   fixing this one and the code breaks: the second "o" in "book" would overwrite the
   position of the first.
3. Intrinsic state that is never used. `create_character("t", True)` records `upper_case`,
   and `Character.value` ignores it, so the run asks for a capital T and prints "this book"
   in lower case.
4. An off-by-one in the capacity check. `Line.add` marks the line full at
   `number_of_characters + 1`, so a line built for ten characters takes eleven.
5. A path around the check. `Line.add_end_of_line` appends to the list without looking
   at `full`, and without setting the line or the position, so it can overflow a line that
   has just refused an ordinary character.
"""

from typing import Protocol, runtime_checkable


class Character:
    """The character as first written. It is meant to be shared, and it cannot be."""

    def __init__(self, value: str, upper_case: bool = False) -> None:
        # Intrinsic properties
        self.value = value
        self.upper_case = upper_case

        # Extrinsic properties
        self.line: Line | None = None
        self.position = 0

    def __str__(self) -> str:
        return self.value


class Line:
    """A line of characters. It writes each character's line and position into the
    character."""

    end_of_line = Character("\n")

    def __init__(self, number_of_characters: int) -> None:
        self.number_of_characters = number_of_characters
        self.chars: list[Character] = []
        self._empty_position = 0
        self._full = False

    def add(self, character: Character) -> bool:
        if not self._full:
            self.chars.append(character)
            character.line = self
            character.position = self._empty_position
            self._empty_position += 1
            if self._empty_position == self.number_of_characters + 1:
                self._full = True
            return True
        else:
            return False

    def add_end_of_line(self) -> None:
        self.chars.append(Line.end_of_line)

    def __str__(self) -> str:
        return "".join(character.value for character in self.chars)


class Page:
    def __init__(self, no: int, number_of_lines: int) -> None:
        self.no = no
        self.lines: list[Line] = []

    def add(self, line: Line) -> None:
        self.lines.append(line)

    def __str__(self) -> str:
        return "".join(str(line) for line in self.lines)


class Book:
    end_of_page = Character("\f")

    def __init__(self, book_name: str, number_of_pages: int) -> None:
        self.book_name = book_name
        self.pages: list[Page] = []

    def add(self, page: Page) -> None:
        self.pages.append(page)

    def __str__(self) -> str:
        return "".join(f"{page}{Book.end_of_page}" for page in self.pages)


@runtime_checkable
class Factory(Protocol):
    def create_character(self, c: str, upper_case: bool) -> Character: ...

    def create_line(self, number_of_characters: int) -> Line: ...

    def create_page(self, no: int, number_of_lines: int) -> Page: ...

    def create_book(self, name: str, number_of_pages: int) -> Book: ...


class BookFactory:
    def __init__(self) -> None:
        self._as: list[Character] = []

    def create_character(self, c: str, upper_case: bool) -> Character:
        return Character(c, upper_case)

    def create_line(self, number_of_characters: int) -> Line:
        return Line(number_of_characters)

    def create_page(self, no: int, number_of_lines: int) -> Page:
        return Page(no, number_of_lines)

    def create_book(self, name: str, number_of_pages: int) -> Book:
        return Book(name, number_of_pages)


def print_the_book() -> None:
    """The book as first written: a capital T is asked for, and "this book" is printed."""
    factory: Factory = BookFactory()
    # Page 1
    line1 = factory.create_line(10)
    line1.add(factory.create_character("t", True))
    for letter in "his book":
        line1.add(factory.create_character(letter, False))
    line1.add_end_of_line()

    page1 = factory.create_page(1, 20)
    page1.add(line1)

    book = factory.create_book("Thinking Design Patterns", 349)
    book.add(page1)
    print(book)
