"""GoF's window, in the design the book starts from: the platform is a subclass of the
window (GoF Motivation, p. 151).

The work that does not depend on the platform is in `Window`. The drawing that does is
left abstract, and each platform's subclass supplies it. That works until a second reason
to subclass arrives: a window that shows an icon, and a dialog with a title.

Problem: "icon window" is a kind of window, and "X window" is a kind of window, so
`XIconWindow` is a class for one pair. Three window kinds and two platforms are six leaf
classes, a third platform adds three, and a fourth kind adds two. Each leaf copies its
platform's drawing code, so the X drawing code is written three times. A mixin class could
share that code, but GoF implementation issue 4 (using multiple inheritance) says it still
"binds an implementation permanently to its interface", and the leaf classes are still one
for each pair. The platform of a window is its class, so it cannot change once the window
exists.
"""

from abc import ABC, abstractmethod

from dev.kaldiroglu.bridge.gof.common import Canvas, heading, section, side_by_side


class Window(ABC):
    """A window. Each platform subclass supplies `draw_rect`, `draw_text` and
    `platform`."""

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height

    @abstractmethod
    def draw_rect(self, canvas: Canvas, x: int, y: int, w: int, h: int) -> None: ...

    @abstractmethod
    def draw_text(self, canvas: Canvas, x: int, y: int, text: str) -> None: ...

    @property
    @abstractmethod
    def platform(self) -> str:
        """The name of the window system this window is tied to."""

    def draw_border(self, canvas: Canvas) -> None:
        self.draw_rect(canvas, 0, 0, self.width, self.height)

    def draw_contents(self, canvas: Canvas) -> None:
        """What this kind of window shows. The window kinds below override it."""
        self.draw_border(canvas)

    def render(self) -> str:
        """Draws the window on a canvas of its own size and returns the drawing."""
        canvas = Canvas(self.width, self.height)
        self.draw_contents(canvas)
        return str(canvas)


class XWindow(Window):
    """A plain window on the X Window System. Draws with +, - and |."""

    def draw_rect(self, canvas: Canvas, x: int, y: int, w: int, h: int) -> None:
        canvas.rectangle(x, y, w, h, "+", "-", "|")

    def draw_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        canvas.text(x, y, text)

    @property
    def platform(self) -> str:
        return "X"


class PMWindow(Window):
    """A plain window on Presentation Manager. Draws with #, = and !."""

    def draw_rect(self, canvas: Canvas, x: int, y: int, w: int, h: int) -> None:
        canvas.rectangle(x, y, w, h, "#", "=", "!")

    def draw_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        canvas.text(x, y, text)

    @property
    def platform(self) -> str:
        return "PM"


class IconWindow(Window, ABC):
    """A second reason to subclass: a window with an icon and a label."""

    def __init__(self, width: int, height: int, label: str) -> None:
        super().__init__(width, height)
        self.label = label

    def draw_contents(self, canvas: Canvas) -> None:
        self.draw_border(canvas)
        self.draw_rect(canvas, 2, 1, 3, 2)  # the icon
        self.draw_text(canvas, 6, 2, self.label)


class TransientWindow(Window, ABC):
    """A third kind of window: a dialog with a title. It needs one new leaf class for each
    platform, and neither of them holds anything new."""

    def __init__(self, width: int, height: int, title: str) -> None:
        super().__init__(width, height)
        self.title = title

    def draw_contents(self, canvas: Canvas) -> None:
        self.draw_border(canvas)
        self.draw_text(canvas, 2, 0, f" {self.title} ")


class XIconWindow(IconWindow):
    """An icon window on X. It holds nothing about icons: it inherits that from
    `IconWindow`, and copies the X drawing code from `XWindow`."""

    def draw_rect(self, canvas: Canvas, x: int, y: int, w: int, h: int) -> None:
        canvas.rectangle(x, y, w, h, "+", "-", "|")

    def draw_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        canvas.text(x, y, text)

    @property
    def platform(self) -> str:
        return "X"


class PMIconWindow(IconWindow):
    """An icon window on Presentation Manager: the same copy, from the other platform."""

    def draw_rect(self, canvas: Canvas, x: int, y: int, w: int, h: int) -> None:
        canvas.rectangle(x, y, w, h, "#", "=", "!")

    def draw_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        canvas.text(x, y, text)

    @property
    def platform(self) -> str:
        return "PM"


class XTransientWindow(TransientWindow):
    """A transient window on X. The X drawing code, for the third time."""

    def draw_rect(self, canvas: Canvas, x: int, y: int, w: int, h: int) -> None:
        canvas.rectangle(x, y, w, h, "+", "-", "|")

    def draw_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        canvas.text(x, y, text)

    @property
    def platform(self) -> str:
        return "X"


class PMTransientWindow(TransientWindow):
    """A transient window on Presentation Manager. The PM drawing code, for the third
    time."""

    def draw_rect(self, canvas: Canvas, x: int, y: int, w: int, h: int) -> None:
        canvas.rectangle(x, y, w, h, "#", "=", "!")

    def draw_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        canvas.text(x, y, text)

    @property
    def platform(self) -> str:
        return "PM"


def kinds_and_platforms() -> tuple[int, int, int]:
    """Counts the window classes: the kinds (the abstract classes), the leaves (one for
    each pair), and the platforms (leaves for each kind)."""
    classes = [Window, *Window.__subclasses__(),
               *(leaf for kind in Window.__subclasses__() for leaf in kind.__subclasses__())]
    kinds = [each for each in classes if getattr(each, "__abstractmethods__", None)]
    leaves = [each for each in classes if each not in kinds]
    return len(kinds), len(leaves), len(leaves) // len(kinds)


def platform_as_superclass() -> None:
    """The platform is a superclass: a leaf class for every pair."""
    heading("GoF Motivation (p. 151) - the platform as a superclass")

    section("the same icon window, once per platform")
    print("\nXIconWindow(...)              PMIconWindow(...)")
    side_by_side(XIconWindow(24, 5, "readme.txt").render(),
                 PMIconWindow(24, 5, "readme.txt").render())

    section("and the same again for a dialog")
    print("\nXTransientWindow(...)         PMTransientWindow(...)")
    side_by_side(XTransientWindow(24, 5, "Save as").render(),
                 PMTransientWindow(24, 5, "Save as").render())

    section("what that cost")
    kinds, leaves, platforms = kinds_and_platforms()
    print("""\
Three window kinds, two platforms, and a leaf class for every pair.
The X drawing code is written three times: in XWindow, XIconWindow
and XTransientWindow. Change how X draws a rectangle and you must
find all three - the compiler will not tell you which one you missed.
""")
    print(f"{kinds} window kinds x {platforms} platforms = {leaves} classes")
    print(f"a third platform             = {kinds * (platforms + 1)}")
    print(f"a fourth window kind         = {(kinds + 1) * platforms}")

    section("and the platform cannot change")
    window: Window = XIconWindow(24, 5, "readme.txt")
    print(f"  window.platform = {window.platform}")
    print("""\
There is no operation on this object that can move it to Presentation
Manager. The platform is its class, chosen when the code was compiled.
The only way to change it is to build a different object - and any
state the original held goes with it.""")
