"""GoF's own example: shared characters in unshared rows, and the same object drawn in two
fonts, because the font was never inside it.
"""

import dataclasses
import re

from printed import by, tidy_code_of

from dev.kaldiroglu.flyweight.gof import document
from dev.kaldiroglu.flyweight.gof.document import LINES, sample_document, two_fonts_context
from dev.kaldiroglu.flyweight.gof.glyphs import (
    CharacterGlyph,
    Font,
    Glyph,
    GlyphContext,
    GlyphFactory,
    Row,
    Window,
)

# A call of the class, such as CharacterGlyph(c), and not its own `class` line.
_CREATES_A_CHARACTER = re.compile(r"(?<!class )\bCharacterGlyph\(")


def characters_held(sample: document.SampleDocument) -> list[Glyph]:
    """Every glyph the rows of the document hold, one for each occurrence."""
    rows = [sample.document.child(i) for i in range(sample.document.child_count)]
    return [row.child(i) for row in rows if row is not None for i in range(row.child_count)]


def drawn(sample: document.SampleDocument) -> Window:
    window = Window()
    context = two_fonts_context(sample.lines)
    context.reset()
    sample.document.draw(window, context)
    return window


def test_sharing_is_counted() -> None:
    """sixty-three characters of text cost sixteen objects, counted from the rows"""
    sample = sample_document()
    held = characters_held(sample)

    assert sample.occurrences == len(held) == sum(map(len, LINES)) == 63
    assert len(sample.factory) == len({id(glyph) for glyph in held}) == 16
    assert len(sample.factory) == len(set("".join(LINES)))
    assert sample.occurrences - len(sample.factory) == 47


def test_the_factory_shares() -> None:
    """the factory returns the same object for a repeated letter"""
    factory = GlyphFactory()

    first = factory.create_character("e")
    second = factory.create_character("e")

    assert first is second
    assert len(factory) == 1


def test_rows_and_columns_are_not_shared() -> None:
    """each create_row is a new object, and a row is still a Glyph, which is what lets it
    hold shared characters"""
    factory = GlyphFactory()

    one = factory.create_row()
    two = factory.create_row()

    assert one is not two
    assert isinstance(one, Glyph)
    assert factory.create_column() is not factory.create_column()


def test_only_the_factory_creates_a_character_glyph() -> None:
    """in the code of the example, CharacterGlyph is called in one place, and that place
    is GlyphFactory"""
    package = tidy_code_of("dev/kaldiroglu/flyweight/gof/glyphs.py") + tidy_code_of(
        "dev/kaldiroglu/flyweight/gof/document.py")

    assert len(_CREATES_A_CHARACTER.findall(package)) == 1
    assert len(_CREATES_A_CHARACTER.findall(tidy_code_of(GlyphFactory))) == 1


def test_the_same_object_is_drawn_in_two_fonts() -> None:
    """the flyweight holds no font: the "i" of each line is one object, drawn in Times on
    the first line and in Courier on the second"""
    sample = sample_document()
    window = drawn(sample)
    first_row, second_row = (sample.document.child(i) for i in range(2))
    assert isinstance(first_row, Row) and isinstance(second_row, Row)

    first = next(r for r in window.rendered if r.charcode == "i" and r.y == 0)
    second = next(r for r in window.rendered if r.charcode == "i" and r.y == 1)

    assert first_row.child(first.x) is second_row.child(second.x)
    assert first.font == Font("Times")
    assert second.font == Font("Courier")
    assert len(window.rendered) == sample.occurrences


def test_the_flyweight_has_no_place_for_a_font() -> None:
    """the character glyph has one attribute, the character code, and slots, so no font
    can be added to it"""
    glyph = GlyphFactory().create_character("a")

    assert [(field.name, field.type) for field in dataclasses.fields(CharacterGlyph)] == [
        ("charcode", str)]
    assert not hasattr(glyph, "__dict__")


def test_the_document_draws_the_text_that_was_typed() -> None:
    """the document draws back the two lines, with the default font"""
    sample = sample_document()
    window = Window()
    sample.document.draw(window, GlyphContext(Font("Helvetica")))

    assert window.text == "\n".join(LINES)
    assert {r.font for r in window.rendered} == {Font("Helvetica")}


def test_times_covers_the_first_line() -> None:
    """the font-ranges run draws 28 positions in Times, the length of the first line"""
    printed = by(document.font_ranges)

    assert sum(line.endswith(": Times") for line in printed) == len(LINES[0]) == 28
    assert sum(line.endswith(": Courier") for line in printed) == len(LINES[1])


# ------------------------------------------------------------------ the runs


def test_the_font_ranges_run() -> None:
    """the gof-font-ranges run prints the text, then each character with its position and
    font"""
    expected = ["Rendered document:", *LINES, "", "Per-glyph rendering (char @ position : font):"]
    for y, (line, font) in enumerate(zip(LINES, ("Times", "Courier"), strict=True)):
        expected += [f"  '{c}' @ ({x},{y}) : {font}" for x, c in enumerate(line)]

    printed = by(document.font_ranges)

    assert printed == expected
    assert "  'n' @ (27,0) : Times" in printed
    assert "  'l' @ (0,1) : Courier" in printed


def test_the_sharing_count_run() -> None:
    """the gof-sharing-count run prints 63 occurrences, 16 flyweights and 47 saved"""
    assert by(document.sharing_count) == [
        "Character occurrences in document : 63",
        "Distinct Character flyweights     : 16",
        "Objects saved by sharing          : 47",
    ]

