"""GoF's glyphs: one shared object for each character, and the font kept outside it.

| GoF role                  | Class            |
|---------------------------|------------------|
| Flyweight                 | `Glyph`          |
| ConcreteFlyweight         | `CharacterGlyph`, GoF's `Character` |
| UnsharedConcreteFlyweight | `Row`, `Column`  |
| FlyweightFactory          | `GlyphFactory`   |
| Client                    | the runs in `document`, with the `GlyphContext` they keep |

GoF's ConcreteFlyweight is named `Character`; here it is `CharacterGlyph`, so that it is
not read as a character of a string. The methods keep the word: `create_character`.

GoF keep the font of each position in a `BTree` of runs of characters (Sample Code,
pp. 202-204). Here `GlyphContext` keeps a `dict` from a position to a font. It holds more
entries than a tree of runs would, and it answers the same question: the font at the
current position.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Font:
    """A font, as a value: two fonts with the same name are equal.

    The font is extrinsic state, kept by a `GlyphContext` (Sample Code, p. 202) and never
    by a `CharacterGlyph`. That is why one shared character can be drawn in many fonts.
    """

    name: str

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True, slots=True)
class Rendered:
    """One drawn glyph: which character, in which font, at which position."""

    charcode: str
    font: Font
    x: int
    y: int


class Window:
    """The drawing surface. It keeps an `(x, y)` cursor, so the position of each glyph is
    worked out while drawing, and it records every character drawn with its font."""

    def __init__(self) -> None:
        self.rendered: list[Rendered] = []
        self._x = 0
        self._y = 0

    def draw(self, charcode: str, font: Font) -> None:
        self.rendered.append(Rendered(charcode, font, self._x, self._y))
        self._x += 1

    def new_line(self) -> None:
        self._x = 0
        self._y += 1

    @property
    def text(self) -> str:
        """The plain text that was drawn, one line for each row."""
        lines: list[str] = []
        for glyph in self.rendered:
            while len(lines) <= glyph.y:
                lines.append("")
            lines[glyph.y] += glyph.charcode
        return "\n".join(lines)


class GlyphContext:
    """The store of extrinsic state: the font at each position of the document
    (Sample Code, p. 202).

    The client keeps this object and passes it to `Glyph.draw`, so the shared characters
    never hold a font themselves.
    """

    def __init__(self, default_font: Font) -> None:
        self._default_font = default_font
        self._fonts: dict[int, Font] = {}
        self._index = 0

    def next(self, step: int = 1) -> None:
        """Moves the position on by `step` glyphs."""
        self._index += step

    def set_font(self, font: Font, span: int = 1) -> None:
        """Gives `font` to the `span` positions that start at the current one."""
        for offset in range(span):
            self._fonts[self._index + offset] = font

    @property
    def font(self) -> Font:
        """The font at the current position."""
        return self._fonts.get(self._index, self._default_font)

    def reset(self) -> None:
        """Goes back to the start of the document, before a walk or a drawing."""
        self._index = 0


class Glyph(ABC):
    """The Flyweight: "declares an interface through which flyweights can receive and act
    on extrinsic state" (Participants, p. 198).

    Every visible element of the document is a glyph. GoF fold Composite into the same
    class: a glyph also has the child operations, so rows and columns can hold other
    glyphs ("Logically, glyphs are Composites", Sample Code, p. 201). A character ignores
    them.
    """

    __slots__ = ()

    @abstractmethod
    def draw(self, window: Window, context: GlyphContext) -> None:
        """Draws this glyph. `context` gives the extrinsic state, the font at the current
        position, which the shared flyweight never stores."""

    def insert(self, glyph: "Glyph") -> None:
        """A character holds no children, so by default this does nothing."""

    def child(self, index: int) -> "Glyph | None":
        return None

    @property
    def child_count(self) -> int:
        return 0


@dataclass(frozen=True, slots=True, eq=False)
class CharacterGlyph(Glyph):
    """The ConcreteFlyweight, GoF's `Character`: it "just stores a character code"
    (Sample Code, p. 201).

    The character code is its only intrinsic state. It does not depend on where the
    character appears, so one `CharacterGlyph` serves every occurrence of that letter in
    the document. It is frozen, and only `GlyphFactory` creates one.
    """

    charcode: str

    def draw(self, window: Window, context: GlyphContext) -> None:
        # The font is extrinsic: it comes from the context and is not stored here.
        window.draw(self.charcode, context.font)
        context.next()


class Row(Glyph):
    """An UnsharedConcreteFlyweight: a row of glyphs, laid out from left to right.

    A row is not shared, because it owns its list of children. It is still a `Glyph`, and
    that is what lets a shared `CharacterGlyph` sit inside an unshared row.
    """

    __slots__ = ("_children",)

    def __init__(self) -> None:
        self._children: list[Glyph] = []

    def insert(self, glyph: Glyph) -> None:
        self._children.append(glyph)

    def child(self, index: int) -> Glyph:
        return self._children[index]

    @property
    def child_count(self) -> int:
        return len(self._children)

    def draw(self, window: Window, context: GlyphContext) -> None:
        for child in self._children:
            child.draw(window, context)
        window.new_line()


class Column(Glyph):
    """An UnsharedConcreteFlyweight: a column of glyphs, usually rows, from top to bottom.
    Like `Row`, it owns its children and is not shared."""

    __slots__ = ("_children",)

    def __init__(self) -> None:
        self._children: list[Glyph] = []

    def insert(self, glyph: Glyph) -> None:
        self._children.append(glyph)

    def child(self, index: int) -> Glyph:
        return self._children[index]

    @property
    def child_count(self) -> int:
        return len(self._children)

    def draw(self, window: Window, context: GlyphContext) -> None:
        for child in self._children:
            child.draw(window, context)


class GlyphFactory:
    """The FlyweightFactory (Sample Code, pp. 204-205): a request for a letter already in
    the pool returns the object that exists, and the first request creates it.

    GoF keep the characters in an array indexed by the character code; here they are a
    `dict` from the character to its glyph. Rows and columns are not shared, so the factory
    creates a new one each time.
    """

    def __init__(self) -> None:
        self._characters: dict[str, CharacterGlyph] = {}

    def create_character(self, c: str) -> CharacterGlyph:
        """Returns the shared flyweight for `c`, and creates it the first time."""
        if (glyph := self._characters.get(c)) is None:
            glyph = self._characters[c] = CharacterGlyph(c)
        return glyph

    def create_row(self) -> Row:
        return Row()

    def create_column(self) -> Column:
        return Column()

    def __len__(self) -> int:
        """How many distinct `CharacterGlyph` flyweights exist."""
        return len(self._characters)
