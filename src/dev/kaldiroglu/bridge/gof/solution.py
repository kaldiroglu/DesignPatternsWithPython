"""GoF's window as a Bridge: the platform is an object the window holds.

The pictures are the same as the ones `problem` draws; the design is not. One `IconWindow`
class and one `TransientWindow` class draw on both platforms, and the platform of a window
that already exists can change: `window.imp = pm`. GoF call the attribute `imp`, and so
does this code.

`WindowImp` offers the window system's primitive operations, not window operations. GoF
Sample Code (p. 157): `Window` keeps "a reference to a WindowImp, the abstract class that
declares an interface to the underlying windowing system." Presentation Manager has no
call that draws a rectangle, so `PMWindowImp.device_rect` builds one from a path of four
points, as GoF's Sample Code does (p. 159). The window never learns this.
"""

from typing import Protocol, runtime_checkable

from dev.kaldiroglu.bridge.gof.common import Canvas, heading, section, side_by_side


@runtime_checkable
class WindowImp(Protocol):
    """The Implementor: the primitive operations of a window system.

    If it grew a `draw_icon` it would stop being an Implementor and become a second copy of
    the abstraction.
    """

    @property
    def platform(self) -> str:
        """The name of the window system behind this implementation."""
        ...

    def device_rect(self, canvas: Canvas, x: int, y: int, width: int, height: int) -> None: ...

    def device_text(self, canvas: Canvas, x: int, y: int, text: str) -> None: ...

    def device_raise(self) -> None:
        """Brings the window to the front. Recorded, not drawn, so a test can see it."""
        ...

    def device_lower(self) -> None: ...

    @property
    def journal(self) -> tuple[str, ...]:
        """What the platform was asked to do, in order."""
        ...


class XWindowImp:
    """A ConcreteImplementor: the X Window System. It knows rectangles and text, and
    nothing about icons, dialogs or titles."""

    platform = "X"

    def __init__(self) -> None:
        self._journal: list[str] = []

    @property
    def journal(self) -> tuple[str, ...]:
        return tuple(self._journal)

    def device_rect(self, canvas: Canvas, x: int, y: int, width: int, height: int) -> None:
        self._journal.append(f"XDrawRectangle({x},{y},{width},{height})")
        canvas.rectangle(x, y, width, height, "+", "-", "|")

    def device_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        self._journal.append(f'XDrawString({x},{y},"{text}")')
        canvas.text(x, y, text)

    def device_raise(self) -> None:
        self._journal.append("XRaiseWindow()")

    def device_lower(self) -> None:
        self._journal.append("XLowerWindow()")


class PMWindowImp:
    """A ConcreteImplementor: IBM's Presentation Manager. It has no call that draws a
    rectangle, so `device_rect` draws a path of four points instead."""

    platform = "PM"

    def __init__(self) -> None:
        self._journal: list[str] = []

    @property
    def journal(self) -> tuple[str, ...]:
        return tuple(self._journal)

    def device_rect(self, canvas: Canvas, x: int, y: int, width: int, height: int) -> None:
        self._journal += ["GpiBeginPath()", "GpiPolyLine(4 points)", "GpiEndPath()"]
        canvas.rectangle(x, y, width, height, "#", "=", "!")

    def device_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        self._journal.append(f'GpiCharStringAt({x},{y},"{text}")')
        canvas.text(x, y, text)

    def device_raise(self) -> None:
        self._journal.append("WinSetWindowPos(HWND_TOP)")

    def device_lower(self) -> None:
        self._journal.append("WinSetWindowPos(HWND_BOTTOM)")


class Window:
    """The Abstraction: what a window is, to the rest of the program.

    Every operation is written in the implementor's primitive operations, never for one
    platform. That is what lets the window kinds and the platforms grow independently.
    """

    def __init__(self, width: int, height: int, imp: WindowImp) -> None:
        self.width = width
        self.height = height
        self.imp = imp

    @property
    def platform(self) -> str:
        return self.imp.platform

    def draw_rect(self, canvas: Canvas, x: int, y: int, w: int, h: int) -> None:
        self.imp.device_rect(canvas, x, y, w, h)

    def draw_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        self.imp.device_text(canvas, x, y, text)

    def draw_border(self, canvas: Canvas) -> None:
        self.draw_rect(canvas, 0, 0, self.width, self.height)

    def raise_window(self) -> None:
        self.imp.device_raise()

    def lower_window(self) -> None:
        self.imp.device_lower()

    def draw_contents(self, canvas: Canvas) -> None:
        """What this kind of window shows. The refined abstractions override it."""
        self.draw_border(canvas)

    def render(self) -> str:
        """Draws the window on a canvas of its own size and returns the drawing."""
        canvas = Canvas(self.width, self.height)
        self.draw_contents(canvas)
        return str(canvas)


class IconWindow(Window):
    """A RefinedAbstraction: it adds to what a window can do, and says nothing about any
    platform. It replaces both `XIconWindow` and `PMIconWindow`."""

    def __init__(self, width: int, height: int, label: str, imp: WindowImp) -> None:
        super().__init__(width, height, imp)
        self.label = label

    def draw_contents(self, canvas: Canvas) -> None:
        self.draw_border(canvas)
        self.draw_rect(canvas, 2, 1, 3, 2)
        self.draw_text(canvas, 6, 2, self.label)


class TransientWindow(Window):
    """A second RefinedAbstraction. It cost one class, and it works on every platform."""

    def __init__(self, width: int, height: int, title: str, imp: WindowImp) -> None:
        super().__init__(width, height, imp)
        self.title = title

    def draw_contents(self, canvas: Canvas) -> None:
        self.draw_border(canvas)
        self.draw_text(canvas, 2, 0, f" {self.title} ")


def platform_behind_an_implementor() -> None:
    """The platform is an object the window holds, and it can change."""
    heading("GoF Bridge (p. 152) - the platform behind an implementor")

    x, pm = XWindowImp(), PMWindowImp()
    kinds = [Window, *Window.__subclasses__()]
    platforms = [x, pm]

    section("one window kind, both platforms")
    print("\nIconWindow(.., x)             IconWindow(.., pm)")
    side_by_side(IconWindow(24, 5, "readme.txt", x).render(),
                 IconWindow(24, 5, "readme.txt", pm).render())

    section("another window kind, the same two platforms")
    print("\nTransientWindow(.., x)        TransientWindow(.., pm)")
    side_by_side(TransientWindow(24, 5, "Save as", x).render(),
                 TransientWindow(24, 5, "Save as", pm).render())

    print("""
One IconWindow class and one TransientWindow class produced all four
pictures - and both would work on a third platform without being
touched.
""")
    print(f"{len(kinds)} window kinds + {len(platforms)} platforms = "
          f"{len(kinds) + len(platforms)} classes")
    print(f"a third platform             = {len(kinds) + len(platforms) + 1}")
    print(f"a fourth window kind         = {len(kinds) + len(platforms) + 1}")

    section("the platform can change while the program runs")
    window = IconWindow(24, 5, "readme.txt", x)
    print(f"  window.platform    = {window.platform}")
    window.imp = pm
    print(f"  window.imp = pm    = {window.platform}   (the same object)")

    section("what each platform was actually asked to do")
    traced = PMWindowImp()
    IconWindow(24, 5, "readme.txt", traced).draw_contents(Canvas(24, 5))
    for call in traced.journal:
        print(f"  PM  {call}")

    traced_x = XWindowImp()
    IconWindow(24, 5, "readme.txt", traced_x).draw_contents(Canvas(24, 5))
    print()
    for call in traced_x.journal:
        print(f"  X   {call}")

    print("""
The window asked for two rectangles and one string, both times.
Presentation Manager has no rectangle call, so its implementor built
each one from a polyline - seven calls against three. The window never
found out, and could not have acted on it if it had.""")
