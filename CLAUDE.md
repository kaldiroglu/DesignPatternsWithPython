# CLAUDE.md

Guidance for Claude Code when working on **Design Patterns with Python**.

*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-27*

## What is here

The Python version of the design-patterns course, started on 2026-11-27, at
`~/Development/Python/Projects/Design Patterns with Python`, remote
`kaldiroglu/DesignPatternsWithPython`, branch `master`. Which repository each example comes
from, the push order and the porting rules are in `~/.claude/CLAUDE.md`, under the
Design Patterns course. They are kept there on purpose: no file in this repository names
another programming language. Ask before every push.

Patterns are written one at a time, and the user reviews each before the next starts.
Strategy was the first.

`~/Development/Python/Projects/Design Patterns` (no "with Python") is an older, separate
folder with one Proxy example. It is not this repository. Leave it alone.

## Layout and style

`README.md` states them in full; read it before porting a pattern. Strategy was rewritten
on 2026-11-28 from a line-by-line port into this form, at the user's request: "You need to
write Pythonic code, always", and "Flat is better than nested". It is the rule for every
later pattern:

- **Pythonic, not translated.** Code a Python developer would write.
- **Flat layout.** `src/dev/kaldiroglu/<pattern>/<example>/<stage>.py`. The namespace root is
  `dev.kaldiroglu`, then the pattern: no `dp` and no family level. `dev` and
  `dev/kaldiroglu` have no `__init__.py` (namespace packages).
- **One module per stage**, holding the classes that stage needs, not one module per class.
  Split a module that passes about 250 lines.
- **A Strategy-like interface is a `typing.Protocol`**, marked `@runtime_checkable`.
  Concrete classes do not inherit from it. An abstract base class is used only where the
  design being taught is inheritance (Strategy's stage three).
- **Frozen dataclasses for values**, a plain dataclass with a public field for a context,
  properties for computed values, operators and `len()`/iteration instead of getters and
  `size()`. No class that only holds static methods; no `None` check that repeats a hint.
- **One runner per pattern**, `<pattern>/__main__.py`, mapping kebab-case run names to plain functions in the stage modules. With no name it lists the runs; an
  unknown name lists them and exits 2.
- **Flat tests.** `tests/<pattern>/test_<example>.py`, plus tests of what each run prints. No `__init__.py` in `tests/`.

## Commands

```bash
uv sync
uv run pytest -q                                  # the whole suite; read the summary line for the total
uv run pytest tests/strategy                      # one pattern
uv run python -m dev.kaldiroglu.strategy          # list the runs
uv run python -m dev.kaldiroglu.strategy pricing-quote-all
```

## Tests are the instrument

- **Every figure and printed line the slides quote has a test.** A test compares the whole
  list of printed lines.
- **Count the code; do not restate its numbers.** `assert 9 == 3 * 3` passes forever.
- **A "this code contains no X" test must strip comments and docstrings first.** Use
  `printed.code_of`, which does that, because well-documented code names what it leaves out.
  Pass it the class, not the module path: a module holds several classes.

## Writing

- No file in this repository names another programming language or its tools: not in
  code, docstrings, printed output, strings, Markdown or diagrams. Describe the Python code
  on its own terms. The check that proves it is in `~/.claude/CLAUDE.md`.
- Plain English for non-native speakers: short sentences, common words, no figures of
  speech, American spelling. Never write "the author".
- A new `.md` file starts with the model name and the date.
- `git add -A` is not safe here either; stage paths explicitly.
