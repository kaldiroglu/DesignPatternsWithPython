"""What both designs of GoF's text view draw on, and the text they draw.

GoF's Motivation draws on a screen. A grid of characters keeps the example honest, because a
border is really drawn and can be seen where it lands, and it is small enough to compare in
a test. Both designs share this module, so they are compared on the same output.
"""

SAMPLE_TEXT = "A decorator conforms to the interface of the component it decorates."
"""The paragraph both designs show in a large view."""


class Canvas:
    """A fixed grid of characters that visual components draw themselves onto."""

    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("canvas must have a positive size")
        self._cells = [[" "] * width for _ in range(height)]

    @property
    def width(self) -> int:
        return len(self._cells[0])

    @property
    def height(self) -> int:
        return len(self._cells)

    def put(self, x: int, y: int, char: str) -> None:
        """Writes one character, and ignores anything that falls outside the grid."""
        if 0 <= y < self.height and 0 <= x < self.width:
            self._cells[y][x] = char

    def text(self, x: int, y: int, text: str) -> None:
        """Writes `text` left to right, starting at (x, y)."""
        for offset, char in enumerate(text):
            self.put(x + offset, y, char)

    def rectangle(self, x: int, y: int, width: int, height: int) -> None:
        """Draws the outline of a rectangle whose top-left corner is (x, y)."""
        for i in range(1, width - 1):
            self.put(x + i, y, "-")
            self.put(x + i, y + height - 1, "-")
        for i in range(1, height - 1):
            self.put(x, y + i, "|")
            self.put(x + width - 1, y + i, "|")
        for corner_x, corner_y in ((x, y), (x + width - 1, y), (x, y + height - 1),
                                   (x + width - 1, y + height - 1)):
            self.put(corner_x, corner_y, "+")

    def __str__(self) -> str:
        """The grid, one line per row, with no line end after the last."""
        return "\n".join("".join(row) for row in self._cells)


def wrap(text: str, width: int, height: int) -> list[str]:
    """Fills `text` into lines of `width` columns, word by word, each line padded to
    `width`, and exactly `height` lines: blank lines added, extra lines cut."""
    lines: list[str] = []
    line = ""
    for word in text.split():
        if not line:
            line = word
        elif len(line) + 1 + len(word) <= width:
            line += " " + word
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    rows = (lines[i] if i < len(lines) else "" for i in range(height))
    return [row[:width].ljust(width) for row in rows]
