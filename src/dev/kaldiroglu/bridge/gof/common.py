"""What both window designs share: a grid of characters to draw on, and the helpers that
print two windows side by side.

A grid of characters is small enough to compare in a test, and each platform draws with
its own characters, so "the same window, drawn by another platform" can be seen.
"""


class Canvas:
    """A fixed grid of characters that windows are drawn on."""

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

    def put(self, x: int, y: int, c: str) -> None:
        """Sets one cell. A cell outside the grid is ignored."""
        if 0 <= y < self.height and 0 <= x < self.width:
            self._cells[y][x] = c

    def text(self, x: int, y: int, s: str) -> None:
        for i, c in enumerate(s):
            self.put(x + i, y, c)

    def rectangle(self, x: int, y: int, width: int, height: int,
                  corner: str, horizontal: str, vertical: str) -> None:
        """Draws the outline of a rectangle with the characters the platform uses."""
        for i in range(1, width - 1):
            self.put(x + i, y, horizontal)
            self.put(x + i, y + height - 1, horizontal)
        for i in range(1, height - 1):
            self.put(x, y + i, vertical)
            self.put(x + width - 1, y + i, vertical)
        for cx, cy in ((x, y), (x + width - 1, y), (x, y + height - 1),
                       (x + width - 1, y + height - 1)):
            self.put(cx, cy, corner)

    def __str__(self) -> str:
        return "\n".join("".join(row) for row in self._cells)


def side_by_side(left: str, right: str) -> None:
    """Prints two drawings next to each other, so the platforms can be compared."""
    left_lines, right_lines = left.split("\n"), right.split("\n")
    width = max(map(len, left_lines)) + 5
    for i in range(max(len(left_lines), len(right_lines))):
        a = left_lines[i] if i < len(left_lines) else ""
        b = right_lines[i] if i < len(right_lines) else ""
        print(f"{a:<{width}}{b}")


def heading(title: str) -> None:
    print("=" * 72)
    print(title)
    print("=" * 72)


def section(title: str) -> None:
    print(f"\n--- {title} {'-' * max(0, 68 - len(title))}")
