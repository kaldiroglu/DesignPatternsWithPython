*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Flyweight — a book, written twice

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A book of pages, lines and characters. `wrong` is the example as it was first written: it
is called a flyweight, and it shares nothing. `correct` is the same example with its faults
fixed. Both are kept, and both are tested, so the difference can be read side by side.

## The modules

| Module | What it holds |
|---|---|
| `wrong` | `Character`, `Line`, `Page`, `Book`, the `Factory` protocol and `BookFactory`, as first written |
| `correct` | The same classes with the faults fixed, and `CharacterFactory` |

![The book](uml/Flyweight%20-%20Book%20-%20Class%20Diagram.png)

## What is wrong with the first version

The two main faults go together:

1. **The factory never shares.** `create_character` creates a new `Character` for every
   request. A list attribute, `_as`, perhaps meant to be the pool, is never read or
   written.
2. **The flyweight stores extrinsic state.** `Character` has `line` and `position`, which
   `Line.add` writes. A comment in the class calls them extrinsic, and the class stores
   them anyway.

The second is why fixing only the first would add a bug instead of the pattern. Share a
`Character` that remembers its own position, and the second "o" of "book" overwrites the
position of the first. A test adds one shared "o" twice to a line: it remembers position
1, and the line holds two.

Three smaller faults go with them:

3. `upper_case` is recorded and then ignored, so the run asks for a capital T and prints
   "this book" in small letters.
4. A line marks itself full at one more than its capacity, so a line built for three takes
   four.
5. `add_end_of_line` appends without looking at the capacity, so it adds to a line that
   has just refused a character.

These classes are kept as written, and a test checks each fault, so that a fix lands in
`correct` and not here.

## The corrected version

| GoF role | Class |
|---|---|
| ConcreteFlyweight | `Character` |
| FlyweightFactory | `CharacterFactory`, through the `Factory` protocol |
| Client | `Line`, `Page`, `Book` and the run |

- `Character` is a frozen dataclass with `raw_value` and `upper_case`: what a letter is,
  wherever it appears. `value` gives the capital when `upper_case` is true.
- `CharacterFactory` keeps a `dict` from a `(letter, case)` pair to its `Character`. The
  case is part of the key, because a capital prints differently: `("t", True)` and
  `("t", False)` are two flyweights.
- A line holds its characters in a list, and a character's position is its index in that
  list, read with `line[position]`. The extrinsic state needs no attribute at all.
- A line, a page and a book each refuse an item past their capacity.

The run types a paragraph of five lines: 236 characters cost 29 objects, and 207
occurrences cost no new object. A test counts the 29 from the objects the lines hold. The
"e" of the first line and the "e" of the second are the same object.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `book-wrong` | `wrong.print_the_book` | "this book", in small letters, then a line end and a page end |
| `book-correct` | `correct.print_the_book` | The paragraph, 236 characters, 29 objects, 207 saved, and one "e" on two lines |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/flyweight/test_book.py
uv run python -m dev.kaldiroglu.flyweight book-wrong
uv run python -m dev.kaldiroglu.flyweight book-correct
```
