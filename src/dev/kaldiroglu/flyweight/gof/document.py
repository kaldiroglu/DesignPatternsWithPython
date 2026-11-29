"""The two-line sample document both runs use, and the runs.

The document is a column of rows of shared characters. One run gives each line its own
font and prints the font of every character drawn; the other counts the objects.
"""

from dataclasses import dataclass

from dev.kaldiroglu.flyweight.gof.glyphs import Column, Font, GlyphContext, GlyphFactory, Window

LINES = ("flyweight is a nice solution", "lightweight is also a nice solution")


@dataclass(frozen=True)
class SampleDocument:
    """A document built from shared characters, with the count of characters typed, so a
    run can set it beside the count of objects created."""

    lines: tuple[str, ...]
    factory: GlyphFactory
    document: Column
    occurrences: int


def sample_document(lines: tuple[str, ...] = LINES) -> SampleDocument:
    """Builds the document: a column of rows, one row for each line."""
    factory = GlyphFactory()
    document = factory.create_column()
    for line in lines:
        row = factory.create_row()
        for c in line:
            row.insert(factory.create_character(c))  # the sharing happens here
        document.insert(row)
    return SampleDocument(lines, factory, document, sum(map(len, lines)))


def two_fonts_context(lines: tuple[str, ...] = LINES) -> GlyphContext:
    """The extrinsic state of the runs: the first line in Times, the second in Courier."""
    context = GlyphContext(Font("Helvetica"))
    context.reset()
    context.set_font(Font("Times"), len(lines[0]))
    context.next(len(lines[0]))
    context.set_font(Font("Courier"), len(lines[1]))
    return context


def font_ranges() -> None:
    """GoF's editor: each character is drawn in the font of its position.

    The font of each line is extrinsic state, kept by the context and not by the shared
    characters.
    """
    sample = sample_document()
    context = two_fonts_context(sample.lines)

    window = Window()
    context.reset()
    sample.document.draw(window, context)

    print("Rendered document:")
    print(window.text)
    print()
    print("Per-glyph rendering (char @ position : font):")
    for glyph in window.rendered:
        print(f"  '{glyph.charcode}' @ ({glyph.x},{glyph.y}) : {glyph.font}")


def sharing_count() -> None:
    """GoF's editor: how many character objects sharing saves."""
    sample = sample_document()

    print(f"Character occurrences in document : {sample.occurrences}")
    print(f"Distinct Character flyweights     : {len(sample.factory)}")
    print(f"Objects saved by sharing          : {sample.occurrences - len(sample.factory)}")
