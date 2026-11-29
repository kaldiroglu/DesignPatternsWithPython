"""GoF's Motivation (p. 175) without the pattern: a text view embellished by subclassing.

Every class here inherits from `TextView`, and a border or a scrollbar is part of a class:
a client that wants a border must make a `BorderedTextView`, and can never take the border
away again. Two embellishments need four subclasses, because the same two in the other order
draw a different picture. `BorderedScrolledTextView` inherits the border, so it copies the
scrollbar drawing; the scrollbar is written twice. With `n` embellishments whose order
matters, the classes for every combination are `1 + sum(perm(n, k))`: 5 for two, 16 for
three. A third embellishment is eleven more classes.
"""

from math import perm

from dev.kaldiroglu.decorator.gof.canvas import SAMPLE_TEXT, Canvas, wrap


class TextView:
    """A view that shows text: the starting point of GoF's Motivation, here the root of
    every subclass."""

    def __init__(self, content_width: int, content_height: int, text: str) -> None:
        self._content_width = content_width
        self._content_height = content_height
        self._text = text

    @property
    def content_width(self) -> int:
        return self._content_width

    @property
    def content_height(self) -> int:
        return self._content_height

    @property
    def width(self) -> int:
        """The width of the whole view, embellishments included."""
        return self._content_width

    @property
    def height(self) -> int:
        """The height of the whole view, embellishments included."""
        return self._content_height

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self._draw_text(canvas, x, y)

    def _draw_text(self, canvas: Canvas, x: int, y: int) -> None:
        """Draws the text. A subclass calls this after making room for its embellishment."""
        for i, line in enumerate(wrap(self._text, self._content_width, self._content_height)):
            canvas.text(x, y + i, line)


class BorderedTextView(TextView):
    """A text view with a border. The class name makes the border part of the object's
    type."""

    @property
    def width(self) -> int:
        return self.content_width + 2

    @property
    def height(self) -> int:
        return self.content_height + 2

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self._draw_text(canvas, x + 1, y + 1)
        canvas.rectangle(x, y, self.width, self.height)


class ScrolledTextView(TextView):
    """A text view with a scrollbar. On its own it is reasonable; the trouble starts when
    someone wants a border too."""

    @property
    def width(self) -> int:
        return self.content_width + 1

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self._draw_text(canvas, x, y)
        self._draw_scrollbar(canvas, x + self.content_width, y, self.height)

    def _draw_scrollbar(self, canvas: Canvas, x: int, y: int, height: int) -> None:
        canvas.put(x, y, "^")
        for i in range(1, height - 1):
            canvas.put(x, y + i, "#")
        canvas.put(x, y + height - 1, "v")


class BorderedScrolledTextView(BorderedTextView):
    """A text view with a border and a scrollbar, the scrollbar inside the border.

    It inherits the border from `BorderedTextView`, so the scrollbar drawing is copied from
    `ScrolledTextView`. Two copies of one scrollbar now exist: fix a bug in one, and the
    other keeps it.
    """

    @property
    def width(self) -> int:
        return self.content_width + 3  # 2 for the border, 1 for the scrollbar

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self._draw_text(canvas, x + 1, y + 1)
        self._draw_scrollbar(canvas, x + 1 + self.content_width, y + 1, self.content_height)
        canvas.rectangle(x, y, self.width, self.height)

    # Copied from ScrolledTextView: this class already inherits from BorderedTextView.
    def _draw_scrollbar(self, canvas: Canvas, x: int, y: int, height: int) -> None:
        canvas.put(x, y, "^")
        for i in range(1, height - 1):
            canvas.put(x, y + i, "#")
        canvas.put(x, y + height - 1, "v")


class ScrolledBorderedTextView(ScrolledTextView):
    """A text view with a border and a scrollbar, the scrollbar outside the border.

    The same two embellishments as `BorderedScrolledTextView` in the other order draw a
    different picture, so they need a fifth class. Under subclassing, every order costs
    another class.
    """

    @property
    def width(self) -> int:
        return self.content_width + 3

    @property
    def height(self) -> int:
        return self.content_height + 2

    def draw(self, canvas: Canvas, x: int, y: int) -> None:
        self._draw_text(canvas, x + 1, y + 1)
        canvas.rectangle(x, y, self.content_width + 2, self.height)  # as in BorderedTextView
        self._draw_scrollbar(canvas, x + self.content_width + 2, y, self.height)


def render(view: TextView) -> str:
    """Draws a view on a canvas of its own size and returns the picture."""
    canvas = Canvas(view.width, view.height)
    view.draw(canvas, 0, 0)
    return str(canvas)


def classes_for_every_order(embellishments: int) -> int:
    """The text view, and a class for each non-empty set of embellishments in each order."""
    return 1 + sum(perm(embellishments, k) for k in range(1, embellishments + 1))


def _show(caption: str, picture: str) -> None:
    print(f"\n{caption}\n{picture}")


def one_subclass_per_combination() -> None:
    """GoF's Motivation by subclassing: one class per combination."""
    print("--- problem: one subclass per combination -------------------------------")
    _show("BorderedTextView(...)", render(BorderedTextView(30, 4, SAMPLE_TEXT)))
    _show("ScrolledTextView(...)", render(ScrolledTextView(30, 4, SAMPLE_TEXT)))
    _show("BorderedScrolledTextView(...)", render(BorderedScrolledTextView(30, 4, SAMPLE_TEXT)))
    _show("ScrolledBorderedTextView(...)", render(ScrolledBorderedTextView(30, 4, SAMPLE_TEXT)))
    print("""Four subclasses for two embellishments, and the scrollbar is written out
twice. A third embellishment would need eleven more classes.""")
