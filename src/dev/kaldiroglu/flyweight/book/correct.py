"""The book example with its five faults fixed: 236 characters of text cost 29 objects.

| GoF role          | Class                                  |
|-------------------|----------------------------------------|
| ConcreteFlyweight | `Character`                            |
| FlyweightFactory  | `CharacterFactory`, through the `Factory` protocol |
| Client            | `Line`, `Page`, `Book` and the run      |

What changed from `wrong`:

1. The factory shares. Two requests for the same letter return the same object, and
   `CharacterFactory.saved` makes the saving a number.
2. The flyweight holds no extrinsic state. `line` and `position` are gone, which is what
   makes sharing possible at all. A character's position is its index in its line.
3. Intrinsic state is used. `upper_case` changes `Character.value`, so a capital letter
   prints as one.
4. The capacity check is right. A line built for ten holds ten.
5. Nothing goes around the check. There is no second way into a line's list.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

TEXT = (
    "Flyweight uses sharing to support large numbers of",
    "fine-grained objects efficiently. A flyweight is a",
    "shared object that can be used in multiple contexts",
    "simultaneously, and it cannot make assumptions about",
    "the context in which it operates.",
)
"""The text of the run: a paragraph, because the saving only shows at volume."""

PAGE_BREAK = "--- page break ---"


@dataclass(frozen=True, slots=True, eq=False)
class Character:
    """The ConcreteFlyweight: the intrinsic state of a character, and nothing else.

    It holds the letter and whether it is a capital. Both are true of the character
    wherever it appears, which is the test for intrinsic state, and that is why one object
    can stand for every occurrence of that letter in the whole book.

    Two things make sharing safe, and they go together: the object is frozen, and only
    `CharacterFactory` creates one, so no other code makes a second "e" that the pool does
    not know about.
    """

    raw_value: str
    upper_case: bool

    @property
    def value(self) -> str:
        """The character as it is printed: a capital when `upper_case` is true."""
        return self.raw_value.upper() if self.upper_case else self.raw_value

    def __str__(self) -> str:
        return self.value


class Line:
    """A line of shared characters, and the place the extrinsic state lives.

    A character's position is not stored anywhere: it is the character's index in this
    line. So the extrinsic state did not need a new home at all.
    """

    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self._chars: list[Character] = []

    def add(self, character: Character) -> bool:
        """Adds a character if there is room, and says whether it did."""
        if self.is_full:
            return False
        self._chars.append(character)
        return True

    @property
    def is_full(self) -> bool:
        return len(self._chars) >= self.capacity

    def __len__(self) -> int:
        return len(self._chars)

    def __getitem__(self, position: int) -> Character:
        """The character at a position: the extrinsic state, read and not stored."""
        return self._chars[position]

    def __iter__(self) -> Iterator[Character]:
        return iter(self._chars)

    def __str__(self) -> str:
        return "".join(character.value for character in self._chars)


class Page:
    """A numbered page of lines. It is not shared: every page has its own content."""

    def __init__(self, no: int, capacity: int) -> None:
        self.no = no
        self.capacity = capacity
        self._lines: list[Line] = []

    def add(self, line: Line) -> bool:
        if len(self._lines) >= self.capacity:
            return False
        self._lines.append(line)
        return True

    @property
    def lines(self) -> tuple[Line, ...]:
        return tuple(self._lines)

    def __str__(self) -> str:
        return "".join(f"{line}\n" for line in self._lines)


class Book:
    """A named book of pages. It is not shared, like its pages and lines."""

    def __init__(self, name: str, capacity: int) -> None:
        self.name = name
        self.capacity = capacity
        self._pages: list[Page] = []

    def add(self, page: Page) -> bool:
        if len(self._pages) >= self.capacity:
            return False
        self._pages.append(page)
        return True

    @property
    def pages(self) -> tuple[Page, ...]:
        return tuple(self._pages)

    @property
    def character_count(self) -> int:
        """The character occurrences in the book, not the objects that hold them."""
        return sum(len(line) for page in self._pages for line in page.lines)

    def __str__(self) -> str:
        return "".join(f"{page}{PAGE_BREAK}\n" for page in self._pages)


@runtime_checkable
class Factory(Protocol):
    """The factory the client works with.

    GoF's Client "maintains a reference to flyweight(s)" (Participants, p. 199), and gets
    them from the factory only (Collaborations, p. 199). A client that creates its pieces
    through this protocol does not reach for the `Character` class itself, and that keeps
    the sharing true.
    """

    def create_character(self, value: str, upper_case: bool) -> Character:
        """Returns the shared flyweight for this letter, and creates it only the first
        time."""
        ...

    def create_line(self, number_of_characters: int) -> Line: ...

    def create_page(self, no: int, number_of_lines: int) -> Page: ...

    def create_book(self, name: str, number_of_pages: int) -> Book: ...


class CharacterFactory:
    """The FlyweightFactory. GoF (Participants, p. 199): it "creates and manages flyweight
    objects" and "ensures that flyweights are shared properly. When a client requests a
    flyweight, the FlyweightFactory object supplies an existing instance or creates one,
    if none exists."

    The key names the whole intrinsic state: the letter and its case together.
    `("t", True)` and `("t", False)` are different flyweights, because they print
    differently. A key without the case would give a small "t" to a caller that asked for
    a capital.
    """

    def __init__(self) -> None:
        # One entry for each distinct intrinsic state, not one for each occurrence.
        self._characters: dict[tuple[str, bool], Character] = {}
        self.requests = 0

    def create_character(self, value: str, upper_case: bool) -> Character:
        self.requests += 1
        key = (value, upper_case)
        if (character := self._characters.get(key)) is None:
            character = self._characters[key] = Character(value, upper_case)
        return character

    def create_line(self, number_of_characters: int) -> Line:
        return Line(number_of_characters)

    def create_page(self, no: int, number_of_lines: int) -> Page:
        return Page(no, number_of_lines)

    def create_book(self, name: str, number_of_pages: int) -> Book:
        return Book(name, number_of_pages)

    def __len__(self) -> int:
        """How many distinct flyweights exist: the size of the pool."""
        return len(self._characters)

    @property
    def saved(self) -> int:
        """The occurrences that cost no new object, because the pool already held one."""
        return self.requests - len(self._characters)


def type_the_text(factory: Factory, text: tuple[str, ...] = TEXT) -> Book:
    """Types `text` into a one-page book, one line for each string. The case of a letter is
    intrinsic, so it is part of what is shared."""
    book = factory.create_book("Design Patterns", 1)
    page = factory.create_page(1, len(text))
    for content in text:
        line = factory.create_line(len(content))
        for c in content:
            line.add(factory.create_character(c.lower(), c.isupper()))
        page.add(line)
    book.add(page)
    return book


def _index_of(line: Line, letter: str) -> int:
    """The position of the first `letter` on a line: extrinsic state, read when needed."""
    for position, character in enumerate(line):
        if character.value == letter:
            return position
    raise ValueError(f"no '{letter}' on this line")


def print_the_book() -> None:
    """With the Flyweight: 236 characters of text, 29 objects, and one "e" on two lines."""
    factory = CharacterFactory()
    book = type_the_text(factory)

    print(book)

    print(f"Character occurrences in the book : {book.character_count}")
    print(f"Requests made to the factory      : {factory.requests}")
    print(f"Distinct flyweights allocated     : {len(factory)}")
    print(f"Occurrences that cost no object   : {factory.saved}")

    # What the solution claims: one object, in many places at once.
    first, second = book.pages[0].lines[:2]
    e_in_line_one = first[_index_of(first, "e")]
    e_in_line_two = second[_index_of(second, "e")]

    print()
    print("The 'e' on line 1 and the 'e' on line 2 are the same object: "
          f"{e_in_line_one is e_in_line_two}")
