"""What both designs of GoF's stream example share: the `Stream` base class, the two
transformations, and the text they write.

GoF's second example, in Known Uses (pp. 183-184), is based on the ET++ streaming classes.
A stream keeps a buffer and calls `_handle_buffer_full` when the buffer fills. That one
moment is where every subclass and every decorator does its work: a file stream writes the
buffer out, a compressing decorator compresses it first.
"""

from abc import ABC, abstractmethod
from typing import final

DEFAULT_BUFFER_SIZE = 64

PAYLOAD = "Rrrésumé of a naïve café —— aä ee ccc"
"""The text both designs write. The "aä" is there on purpose: folding "ä" to "a" makes a run
of two, which compression can use only when it runs after the folding. So the two orders of
the same two decorators write different bytes."""

_FOLDINGS = {
    "á": "a", "à": "a", "â": "a", "ä": "a",
    "é": "e", "è": "e", "ê": "e", "ë": "e",
    "í": "i", "ï": "i", "î": "i",
    "ó": "o", "ô": "o", "ö": "o",
    "ú": "u", "ü": "u", "û": "u",
    "ç": "c", "ñ": "n", "ß": "ss",
}


def compress(text: str) -> str:
    """Run-length encoding: a run of two or more equal characters becomes the length of the
    run and the character. `"aaabbc"` becomes `"3a2bc"`."""
    out: list[str] = []
    i = 0
    while i < len(text):
        char = text[i]
        run = 1
        while i + run < len(text) and text[i + run] == char:
            run += 1
        if run >= 2:
            out.append(str(run))
        out.append(char)
        i += run
    return "".join(out)


def to_ascii7(text: str) -> str:
    """Folds accented letters onto their 7-bit forms; any other character outside 7-bit
    ASCII becomes `?`."""
    out: list[str] = []
    for char in text:
        if ord(char) < 128:
            out.append(char)
        elif (folded := _FOLDINGS.get(char.lower())) is None:
            out.append("?")
        else:
            out.append(folded.upper() if char.isupper() else folded)
    return "".join(out)


class Stream(ABC):
    """The Component of GoF's stream example: it takes values into a buffer, and calls
    `_handle_buffer_full` when the buffer is full and once more on `close`."""

    def __init__(self, buffer_size: int = DEFAULT_BUFFER_SIZE) -> None:
        if buffer_size <= 0:
            raise ValueError("buffer size must be positive")
        self._buffer = ""
        self._buffer_size = buffer_size

    @final
    def put_int(self, value: int) -> None:
        self.put_string(str(value))

    @final
    def put_string(self, value: str) -> None:
        self._buffer += value
        if len(self._buffer) >= self._buffer_size:
            self._handle_buffer_full()

    def close(self) -> None:
        """Flushes what is left. A decorator must also close what it wraps."""
        if self._buffer:
            self._handle_buffer_full()

    @abstractmethod
    def _handle_buffer_full(self) -> None:
        """Called when the buffer fills up, and once more on `close`."""

    @final
    def _take_buffer(self) -> str:
        """Empties the buffer and returns what was in it."""
        contents, self._buffer = self._buffer, ""
        return contents
