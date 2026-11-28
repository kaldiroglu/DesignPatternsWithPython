"""Helpers the tests share: what a run prints, the code of a source file, and the objects
an object holds."""

import contextlib
import inspect
import io
import re
import textwrap
import tokenize
from collections import deque
from collections.abc import Callable
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
_SPACE_BEFORE_PUNCTUATION = re.compile(r" +(?=[().,:\[\]])")


def by(run: Callable[[], object]) -> list[str]:
    """Runs `run` and returns the lines it printed, without the line ends."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run()
    return buffer.getvalue().splitlines()


def code_of(target: str | type | Callable[..., object]) -> str:
    """Returns the code of a source file under src/, or of one class or function, without
    its comments and docstrings.

    `target` is a path relative to src/, or the class or function itself. A module holds
    several classes, so a test about one class reads that class and nothing else.

    A test that proves some code contains no X must not match the code's own documentation,
    because well-documented code names what it leaves out.
    """
    if isinstance(target, str):
        source = (SRC / target).read_text(encoding="utf-8")
    else:
        source = textwrap.dedent(inspect.getsource(target))
    kept = []
    previous = tokenize.INDENT
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT:
            continue
        # A string that stands alone as a statement is a docstring.
        if token.type == tokenize.STRING and previous in (
            tokenize.INDENT, tokenize.NEWLINE, tokenize.DEDENT, tokenize.NL
        ):
            previous = token.type
            continue
        kept.append(token)
        previous = token.type
    return tokenize.untokenize((t.type, t.string) for t in kept)


def tidy_code_of(target: str | type | Callable[..., object]) -> str:
    """Returns `code_of(target)` with the spaces before ( ) . , : [ ] removed.

    `code_of` rebuilds the source from its tokens, and that puts a space after every name:
    `self._rule.price_for(basket)` comes back as `self ._rule .price_for (basket )`. After
    this function it reads as it was written, so a test can search for a call or a `case`
    line in the form a reader expects.
    """
    return _SPACE_BEFORE_PUNCTUATION.sub("", code_of(target))


def count_of(code: str, text: str) -> int:
    """How many times `text` occurs in `code`."""
    return code.count(text)


def held_by(holder: object) -> list[object]:
    """The objects `holder`'s attributes refer to: each attribute's value, and the items of
    an attribute that is a `list`, `tuple`, `set`, `deque` or `dict` (its values).

    A test counts what an object holds from the object itself, not from a number the code
    reports about itself.
    """
    held: list[object] = []
    for value in vars(holder).values():
        held.append(value)
        if isinstance(value, dict):
            held.extend(value.values())
        elif isinstance(value, (list, tuple, set, frozenset, deque)):
            held.extend(value)
    return held
