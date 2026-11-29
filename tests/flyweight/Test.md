*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Tests — Flyweight

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

88 pytest tests in seven test modules, in one flat folder. They check every printed line
and every claim of the Flyweight examples: the forest, the book written twice, GoF's
glyphs, the market data feed, the pool that is not a flyweight, the homework, what each
run prints, and that the runner starts every run.

The benefit of this pattern is a number, so the tests count. They count objects by
identity, `len({id(x) for x in ...})`, over objects that are all still held, and set that
count beside the factory's own count. They never measure memory with a tool whose figure
depends on the Python version: every byte figure is worked out from the objects held.

All 88 are **unit tests**: no network, and no file written. Thirteen of them start the
runner in a separate Python process, as a trainer does in class. The folder runs in about
five seconds.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_forest.py` | 10 | Without sharing, 10,000 trees load 10,000 textures and hold 10,000 texture objects. With sharing, two loads and the bytes of two; two calls for one kind give one object; the trees hold two type objects; color is part of the key; `get_type` takes the name and the color and nothing else; each load names its kind; a tree draws its type at its own position. What the two runs print. |
| `test_book.py` | 14 | The first version: its factory creates a new object every time; one shared character added twice keeps only the second position; it ignores `upper_case`; a line for 3 takes 4; `add_end_of_line` appends after a refusal. The corrected version: one object for one letter and case; the case is part of the key; a full line refuses, and `add` is its only public method that takes a character; 236 characters cost 29 objects, counted from the lines; "hello" and "held" share five objects; the character is frozen with two attributes. What the two runs print, the first with its form feed. |
| `test_glyphs.py` | 10 | 63 characters cost 16 objects, counted from the rows; the factory shares; rows and columns are not shared and are glyphs; only `GlyphFactory` calls `CharacterGlyph(...)`; the "i" of both lines is one object drawn in Times and in Courier; the glyph has one attribute and no `__dict__`; the document draws back its text; Times covers the 28 positions of the first line. What the two runs print. |
| `test_quote.py` | 11 | A literal is one object however often a loop uses it; two decoded symbols are equal and are two objects; the problem holds one symbol object for each of 10,000 ticks; the solution holds one; the quote has 13 attributes, then 6; a second definition gives the same object; a different one raises `ValueError` and changes nothing; eight threads at once get one instrument; an instrument is frozen and compared by identity. What the two runs print. |
| `test_pool.py` | 9 | A flyweight factory gives the same object twice; a pool gives a different one; a pool of one gives the second caller nothing, while a factory serves a thousand; only the pool takes objects back; a connection changes when lent, and the flyweight is frozen; `close` and a `with` block give a connection back; a second release does nothing; a pool opens its connections once. What the run prints, with no time limit. |
| `test_homework.py` | 18 | Three test classes. `TestTileMap` (6): 250,000 squares hold 5 tiles, 5 loads; a map 2,500 times larger holds the same sprite bytes; two grass squares hold one tile; the cost of a row; `get` takes a terrain and a cost and nothing else; the run. `TestLogSources` (5): 30,000 lines hold 3 sources; the method is part of the key; the event's four attributes and its line; two lines share one source; the run. `TestParticles` (7): 100,000 particles need 4 types; two sparks share one; the varying state is five arrays of numbers and a list, so a thousand particles hold four objects of their own; the heavier particle falls faster; the lifetime comes from the type; the computed position is the position frame by frame; the run. |
| `test_runner.py` | 16 | With no name, the runner lists all 12 runs. Each run name exits with status 0 and prints the same lines as its function. Only the pool run prints lines that depend on the threads. An unknown name exits with status 2. There are 12 runs, each a different function. |
| **Total** | **88** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results. They read the
signature or the type hints of a method, the attributes of a dataclass or an object, or
the code of the example without its comments and docstrings (`printed.tidy_code_of`).

- `test_the_factory_loads_the_texture` proves that `TreeFactory.get_type` takes a name and
  a color, both strings, and nothing else.
- `test_the_factory_loads_the_sprite` proves the same of `TileFactory.get`: a terrain and a
  cost.
- `test_only_the_factory_creates_a_character_glyph` proves that the code of the `gof`
  example calls `CharacterGlyph(...)` once, inside `GlyphFactory`.
- `test_the_flyweight_has_no_place_for_a_font` proves that `CharacterGlyph` has one
  attribute, a `str`, and no `__dict__`.
- `test_the_flyweight_cannot_change` proves that the corrected `Character` has two
  attributes and is frozen.
- `test_the_corrected_line_has_no_path_around_the_check` proves that `add` is the only
  public method of the corrected `Line` whose hints take a `Character`, and that no public
  attribute of a line is a list.
- `test_the_tick_has_six_attributes_instead_of_thirteen` counts the attributes of both
  `Quote` classes.
- `test_the_event_carries_only_what_varies` lists the attributes of `LogEvent`.
- `test_the_varying_state_is_arrays_of_numbers` proves that a `ParticleSystem` holds five
  arrays of numbers and one list, and that its particles hold no object but their types
  (`printed.held_by`).
- `test_only_the_pool_takes_objects_back` proves that `ConnectionPool` has `release` and
  `CharacterFactory` has neither `release` nor `return_to`.

On 2026-11-29 each of these tests was tried against a changed copy of its module, and each
failed as it should, alone in the folder: `get_type` was given a parameter
`texture: bytes | None = None`; `document` an import of `CharacterGlyph` and a module-level
`CharacterGlyph("x")`; `CharacterGlyph` a field `font: Font | None = None`;
`TileFactory.get` a parameter `sprite: bytes | None = None`; `ParticleSystem` a list
attribute `_ages`; the solution's `Quote` a field `symbol: str = ""`; the corrected
`Character` a field `position: int = 0`; `CharacterFactory` a method `release`; and
`LogEvent` a field `class_name: str = ""`. On 2026-11-30 the corrected `Line` was given an
`add_end_of_line` method, and in a second try its list was made public as `chars`; each
failed only `test_the_corrected_line_has_no_path_around_the_check`. Each file was then put
back and compared with `cmp`.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each run test
  compares the whole list. The book-wrong run ends its page with a form feed, which
  `splitlines` reads as a line end, so its test reads the raw output with pytest's
  `capsys`.
- **Counted, not restated.** Objects are counted by identity over objects that are still
  held, so no two of them can share an `id`. A figure such as 29 objects is checked against
  the factory, against the objects the lines hold, and against the distinct letters of the
  text.
- **No chance.** The pool run's ten requests run on ten threads, so the order of their
  lines, and which connection each gets, change from run to run. `test_pool.py` runs it
  with no time limit, checks the request lines as a set, and checks every other line
  exactly. The runner test replaces each line that depends on the threads with one mark
  before it compares. The thread test of the registry checks only what every order of the
  threads gives: one instrument and no error.
- **The pool waits only where nothing can answer.** A borrow that times out in a test is
  one that no release could answer, because no other thread holds a connection.

## Run it with

```bash
cd "Design Patterns with Python"

# all 88
uv run pytest tests/flyweight

# one example
uv run pytest tests/flyweight/test_forest.py

# the runner
uv run pytest tests/flyweight/test_runner.py
```
