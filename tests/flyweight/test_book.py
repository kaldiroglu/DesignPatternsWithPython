"""The book example twice: the faults of the first version, kept so that they are fixed in
the right place, then what the corrected version saves, as a count.
"""

import dataclasses
import inspect
import typing

import pytest
from printed import by

from dev.kaldiroglu.flyweight.book import correct, wrong
from dev.kaldiroglu.flyweight.book.correct import TEXT, Character, CharacterFactory

# ------------------------------------------------------------------ the problem


def test_the_first_factory_creates_a_new_object_every_time() -> None:
    """the first factory creates a new object for every character"""
    factory = wrong.BookFactory()

    first = factory.create_character("e", False)
    second = factory.create_character("e", False)

    assert first is not second


def test_the_first_character_stores_its_position() -> None:
    """the first version stores extrinsic state on the character: one object added twice
    keeps only the second position, and the line still counts two"""
    factory = wrong.BookFactory()
    line = factory.create_line(10)

    shared = factory.create_character("o", False)
    line.add(shared)  # position 0
    line.add(shared)  # the same object, added again

    assert shared.position == 1
    assert len(line.chars) == 2


def test_the_first_character_ignores_its_case() -> None:
    """the first version records upper_case and then prints a small letter"""
    capital = wrong.BookFactory().create_character("t", True)

    assert capital.upper_case
    assert capital.value == "t"


def test_the_first_line_takes_one_character_too_many() -> None:
    """the first line takes one character more than it was built for: a line for 3 holds
    4"""
    factory = wrong.BookFactory()
    line = factory.create_line(3)

    accepted = [line.add(factory.create_character("x", False)) for _ in range(4)]

    assert accepted == [True] * 4
    assert len(line.chars) == line.number_of_characters + 1


def test_the_end_of_line_goes_around_the_check() -> None:
    """the first line's add_end_of_line appends after the line has refused a character"""
    factory = wrong.BookFactory()
    line = factory.create_line(1)
    line.add(factory.create_character("a", False))
    line.add(factory.create_character("b", False))

    refused = line.add(factory.create_character("c", False))
    line.add_end_of_line()

    assert not refused
    assert str(line) == "ab\n"


# ------------------------------------------------------------------ the solution


def test_the_factory_returns_one_object_for_each_intrinsic_state() -> None:
    """the corrected factory returns the same object for the same letter"""
    factory = CharacterFactory()

    first = factory.create_character("e", False)
    second = factory.create_character("e", False)

    assert first is second
    assert factory.requests == 2
    assert len(factory) == 1
    assert factory.saved == 1


def test_case_is_part_of_the_key() -> None:
    """case is part of the key, because it changes what is printed"""
    factory = CharacterFactory()

    lower = factory.create_character("t", False)
    upper = factory.create_character("t", True)

    assert lower is not upper
    assert lower.value == "t"
    assert upper.value == "T"
    assert len(factory) == 2


def test_the_corrected_line_refuses_the_character_that_overflows_it() -> None:
    """the corrected line refuses the fourth character of a line for three"""
    factory = CharacterFactory()
    line = factory.create_line(3)

    assert line.add(factory.create_character("a", False))
    assert line.add(factory.create_character("b", False))
    assert line.add(factory.create_character("c", False))
    assert not line.add(factory.create_character("d", False))
    assert len(line) == line.capacity
    assert line.is_full


def test_the_corrected_line_has_no_path_around_the_check() -> None:
    """`add` is the only public method of the corrected line that takes a character, and
    the line keeps its characters in no public list"""
    factory = CharacterFactory()
    line = factory.create_line(1)
    line.add(factory.create_character("a", False))

    character_takers = [
        name
        for name, member in inspect.getmembers(correct.Line, inspect.isfunction)
        if not name.startswith("_")
        and Character in typing.get_type_hints(member).values()
    ]

    assert character_takers == ["add"], "no add_end_of_line beside add"
    public = {name: value for name, value in vars(line).items() if not name.startswith("_")}
    assert not any(isinstance(value, list) for value in public.values()), \
        "the characters are reached by index or iteration, never as a list"
    assert len(line) == 1


def test_a_paragraph_costs_far_fewer_objects_than_it_has_characters() -> None:
    """a paragraph of 236 characters costs 29 objects, counted from the book's lines"""
    factory = CharacterFactory()
    book = correct.type_the_text(factory)
    held = [character for page in book.pages for line in page.lines for character in line]
    typed = "".join(TEXT)

    assert book.character_count == len(typed) == len(held) == 236
    assert factory.requests == len(typed)
    assert len(factory) == len({id(character) for character in held}) == 29
    assert len(factory) == len({(c.lower(), c.isupper()) for c in typed})
    assert factory.saved == len(typed) - len(factory) == 207


def test_one_object_is_in_many_places_at_once() -> None:
    """the same object really is in two places at once: "hello" and "held" are nine
    occurrences and five objects"""
    factory = CharacterFactory()
    one = factory.create_line(20)
    two = factory.create_line(20)
    for c in "hello":
        one.add(factory.create_character(c, False))
    for c in "held":
        two.add(factory.create_character(c, False))

    assert one[1] is two[1]  # the "e" on both lines
    assert one[0] is two[0]  # the "h" on both lines
    assert len(one) + len(two) == 9
    assert len({id(character) for character in [*one, *two]}) == len(set("hello" + "held"))


def test_the_flyweight_cannot_change() -> None:
    """the corrected character is frozen and has two attributes, both intrinsic"""
    character = CharacterFactory().create_character("e", False)

    assert [field.name for field in dataclasses.fields(Character)] == ["raw_value",
                                                                       "upper_case"]
    with pytest.raises(dataclasses.FrozenInstanceError):
        character.raw_value = "x"  # type: ignore[misc]


# ------------------------------------------------------------------ the runs


def test_the_wrong_run(capsys: pytest.CaptureFixture[str]) -> None:
    """the book-wrong run prints "this book" in small letters, a line end and a page end"""
    wrong.print_the_book()

    assert capsys.readouterr().out == "this book\n\f\n"


def test_the_correct_run() -> None:
    """the book-correct run prints the text, 236 characters, 29 objects, 207 saved, and
    one "e" in two lines"""
    assert by(correct.print_the_book) == [
        *TEXT,
        "--- page break ---",
        "",
        "Character occurrences in the book : 236",
        "Requests made to the factory      : 236",
        "Distinct flyweights allocated     : 29",
        "Occurrences that cost no object   : 207",
        "",
        "The 'e' on line 1 and the 'e' on line 2 are the same object: True",
    ]
