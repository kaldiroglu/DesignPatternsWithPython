*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Flyweight — GoF's document editor

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

GoF's own example of the pattern (Flyweight, pp. 195–206). The Intent (p. 195): "Use
sharing to support large numbers of fine-grained objects efficiently."

A document editor would like every character to be an object, so that characters,
lines and tables are drawn and formatted in the same way. One object for each character
of a document is too many. GoF share one object for each distinct character: "A
flyweight is a shared object that can be used in multiple contexts simultaneously"
(Motivation, p. 196).

## The modules

| Module | What it holds |
|---|---|
| `glyphs` | `Glyph`, `CharacterGlyph`, `Row`, `Column`, `GlyphFactory`, `GlyphContext`, `Font`, `Window` |
| `document` | The two-line sample document, and the two runs |

![GoF's glyphs](uml/Flyweight%20-%20Glyphs%20(GoF)%20-%20Class%20Diagram.png)

| GoF role | Class | What it does |
|---|---|---|
| Flyweight | `Glyph` | "declares an interface through which flyweights can receive and act on extrinsic state" (Participants, p. 198) |
| ConcreteFlyweight | `CharacterGlyph`, GoF's `Character` | Holds the character code and nothing else |
| UnsharedConcreteFlyweight | `Row`, `Column` | Own their children, so they are not shared |
| FlyweightFactory | `GlyphFactory` | Returns the existing glyph for a character, and creates it the first time |
| Client | the runs in `document` | Keep the `GlyphContext`, the extrinsic state, and pass it to `draw` |

## Intrinsic and extrinsic state

| State | Where it is | Here |
|---|---|---|
| Intrinsic | In the flyweight | the character code |
| Extrinsic | Passed in by the client | the font and the position |

A `CharacterGlyph` holds only its character code, so one `CharacterGlyph("i")` serves
every "i" in the document. The font of each position is kept by a `GlyphContext`, and the
position by the `Window` while it draws.

## Choices worth seeing

- **The name.** GoF's ConcreteFlyweight is called `Character`. Here it is
  `CharacterGlyph`, so it is not read as a character of a string. The factory method
  keeps the word: `create_character`.
- **Composite in the same class.** GoF fold Composite into `Glyph` ("Logically, glyphs are
  Composites", Sample Code, p. 201), so `Glyph` has `insert`, `child` and `child_count`. A
  character ignores them; a row and a column hold children. `Glyph` is an abstract base
  class because the design taught is this shared hierarchy.
- **A `dict` for the fonts.** GoF keep the font of each position in a `BTree` of runs of
  characters (Sample Code, pp. 202–204), which stays small because fonts change rarely.
  `GlyphContext` keeps a `dict` from a position to a font instead. It holds one entry for
  each position, and it answers the same question: the font at the current position.
- **A `dict` for the characters.** GoF's `GlyphFactory` keeps an array of 128 entries
  indexed by the character code (Sample Code, pp. 204–205). Here it is a `dict` from the
  character to its glyph.
- **Only the factory creates a character.** `CharacterGlyph` is a frozen dataclass with
  slots, so it cannot change and no font can be added to it. A test reads the code of the
  example and finds one call of `CharacterGlyph(...)`, in `GlyphFactory`.

## What the runs show

The document has two lines, "flyweight is a nice solution" and "lightweight is also a nice
solution". The first line is set in Times and the second in Courier, in the
`GlyphContext`.

`gof-sharing-count` counts the objects:

```
Character occurrences in document : 63
Distinct Character flyweights     : 16
Objects saved by sharing          : 47
```

`gof-font-ranges` draws the document and prints the font of each character. The "i" of
the first line is drawn in Times and the "i" of the second in Courier, and it is the same
object: the font was never inside it. Times covers 28 positions, the length of the first
line.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `gof-font-ranges` | `document.font_ranges` | The text, then each character with its position and font |
| `gof-sharing-count` | `document.sharing_count` | 63 occurrences, 16 flyweights, 47 saved |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/flyweight/test_glyphs.py
uv run python -m dev.kaldiroglu.flyweight gof-font-ranges
uv run python -m dev.kaldiroglu.flyweight gof-sharing-count
```
