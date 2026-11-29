"""GoF's window: the platform as a superclass, the platform behind a `WindowImp`, and the
two compared.

The comparison tests count the classes of each module rather than multiplying numbers
written in the test, so the figures are the ones a reader can count on each diagram.
"""

import inspect
from types import ModuleType

import pytest
from printed import by

from dev.kaldiroglu.bridge.gof import problem, solution
from dev.kaldiroglu.bridge.gof.common import Canvas
from dev.kaldiroglu.bridge.gof.problem import (
    PMIconWindow,
    PMWindow,
    XIconWindow,
    XTransientWindow,
    XWindow,
)
from dev.kaldiroglu.bridge.gof.solution import (
    IconWindow,
    PMWindowImp,
    TransientWindow,
    Window,
    WindowImp,
    XWindowImp,
)

X_BOX = "+------+\n|      |\n+------+"
PM_BOX = "#======#\n!      !\n#======#"


def defined_in(module: ModuleType) -> list[type]:
    """The classes a module defines, not the ones it imports."""
    return [value for value in vars(module).values()
            if isinstance(value, type) and value.__module__ == module.__name__]


class WebWindowImp:
    """A third platform, written in a test: it has the protocol's members and inherits
    nothing."""

    platform = "Web"

    def __init__(self) -> None:
        self._journal: list[str] = []

    def device_rect(self, canvas: Canvas, x: int, y: int, width: int, height: int) -> None:
        self._journal.append("canvas.strokeRect")
        canvas.rectangle(x, y, width, height, "o", ".", ":")

    def device_text(self, canvas: Canvas, x: int, y: int, text: str) -> None:
        self._journal.append("canvas.fillText")
        canvas.text(x, y, text)

    def device_raise(self) -> None:
        self._journal.append("z-index++")

    def device_lower(self) -> None:
        self._journal.append("z-index--")

    @property
    def journal(self) -> tuple[str, ...]:
        return tuple(self._journal)


# The platform as a superclass


def test_platforms_draw_differently() -> None:
    """problem: each platform draws its own way"""
    assert XWindow(8, 3).render() == X_BOX
    assert PMWindow(8, 3).render() == PM_BOX


def test_one_class_per_combination() -> None:
    """problem: a window kind must be written once per platform"""
    on_x = XIconWindow(14, 5, "a.txt").render()
    on_pm = PMIconWindow(14, 5, "a.txt").render()

    assert "a.txt" in on_x and "a.txt" in on_pm
    assert on_x != on_pm


def test_the_platform_is_fixed_at_construction() -> None:
    """problem: the platform is the class, so it cannot change once the object exists"""
    assert XIconWindow(14, 5, "a.txt").platform == "X"
    assert PMIconWindow(14, 5, "a.txt").platform == "PM"
    assert not hasattr(XIconWindow(14, 5, "a.txt"), "imp")


def test_the_platform_code_is_duplicated() -> None:
    """problem: the X drawing code exists three times over"""
    x_classes = (XWindow, XIconWindow, XTransientWindow)

    assert XWindow(8, 3).platform == "X"
    assert XIconWindow(8, 3, "a").platform == "X"
    assert XTransientWindow(8, 3, "a").platform == "X"
    assert all("draw_rect" in vars(each) for each in x_classes)


def test_kinds_multiply_platforms() -> None:
    """problem: kinds multiply platforms; counted from the module's classes"""
    kinds, leaves, platforms = problem.kinds_and_platforms()

    assert (kinds, platforms) == (3, 2)
    assert leaves == kinds * platforms == 6
    assert kinds * (platforms + 1) == 9
    assert (kinds + 1) * platforms == 8


# The platform behind a WindowImp


def test_one_kind_many_platforms() -> None:
    """solution: one window kind, every platform"""
    assert Window(8, 3, XWindowImp()).render() == X_BOX
    assert Window(8, 3, PMWindowImp()).render() == PM_BOX


def test_one_platform_many_kinds() -> None:
    """solution: one platform, every window kind"""
    x = XWindowImp()
    icon = IconWindow(14, 5, "a.txt", x).render()
    dialog = TransientWindow(14, 5, "Save", x).render()

    assert "a.txt" in icon and "Save" in dialog
    assert icon != dialog


def test_the_implementation_is_chosen_at_run_time() -> None:
    """solution: the implementation can be swapped on a window that already exists"""
    window = IconWindow(14, 5, "a.txt", XWindowImp())
    on_x = window.render()
    assert window.platform == "X"

    window.imp = PMWindowImp()

    assert window.platform == "PM"
    assert window.render() != on_x


def test_the_abstraction_uses_primitives_only() -> None:
    """solution: the abstraction speaks only in primitive operations, and never learns how
    they are met"""
    traced = PMWindowImp()
    IconWindow(14, 5, "a.txt", traced).draw_contents(Canvas(14, 5))

    assert len(traced.journal) == 7
    assert traced.journal[0].startswith("GpiBeginPath")
    assert traced.journal[1].startswith("GpiPolyLine")
    assert traced.journal[-1].startswith("GpiCharStringAt")

    on_x = XWindowImp()
    IconWindow(14, 5, "a.txt", on_x).draw_contents(Canvas(14, 5))
    assert len(on_x.journal) == 3  # X has a rectangle call, so it uses it


def test_a_new_platform_costs_one_class() -> None:
    """solution: a new platform costs one class and works with every window kind at once"""
    web = WebWindowImp()

    assert isinstance(web, WindowImp)
    assert "o...." in IconWindow(14, 5, "a.txt", web).render()
    assert "Save" in TransientWindow(14, 5, "Save", web).render()


def test_a_window_needs_an_implementation() -> None:
    """solution: a window needs an implementation: the parameter has no default"""
    assert inspect.signature(Window).parameters["imp"].default is inspect.Parameter.empty
    with pytest.raises(TypeError):
        Window(8, 3)  # type: ignore[call-arg]


# The two compared


def test_the_same_icon_window_on_x() -> None:
    """both designs draw the same icon window on X"""
    assert XIconWindow(14, 5, "a.txt").render() == IconWindow(14, 5, "a.txt", XWindowImp()).render()


def test_the_same_icon_window_on_pm() -> None:
    """both designs draw the same icon window on Presentation Manager"""
    assert (PMIconWindow(14, 5, "a.txt").render()
            == IconWindow(14, 5, "a.txt", PMWindowImp()).render())


def test_nine_classes_become_six() -> None:
    """nine classes become six, and a third platform costs three against one; counted from
    the two modules"""
    naive = defined_in(problem)
    bridged = defined_in(solution)

    assert len(naive) == 9, "every class on the problem diagram"
    assert len(bridged) == 6, "every class on the solution diagram"
    leaves = [each for each in naive if not inspect.isabstract(each)]
    assert len(leaves) == 6, "leaf classes, one per pair"
    kinds = len(naive) - len(leaves)
    assert kinds == 3, "abstract kinds above the leaves"
    assert len(leaves) == kinds * 2, "leaves are kinds x platforms"
    assert kinds * 3 == 9, "leaves after a third platform"
    assert len(bridged) + 1 == 7, "classes after a third platform"


# What the runs print


def test_problem_run() -> None:
    assert by(problem.platform_as_superclass) == [
        "=" * 72,
        "GoF Motivation (p. 151) - the platform as a superclass",
        "=" * 72,
        "",
        "--- the same icon window, once per platform -----------------------------",
        "",
        "XIconWindow(...)              PMIconWindow(...)",
        "+----------------------+     #======================#",
        "| +-+                  |     ! #=#                  !",
        "| +-+ readme.txt       |     ! #=# readme.txt       !",
        "|                      |     !                      !",
        "+----------------------+     #======================#",
        "",
        "--- and the same again for a dialog -------------------------------------",
        "",
        "XTransientWindow(...)         PMTransientWindow(...)",
        "+- Save as ------------+     #= Save as ============#",
        "|                      |     !                      !",
        "|                      |     !                      !",
        "|                      |     !                      !",
        "+----------------------+     #======================#",
        "",
        "--- what that cost ------------------------------------------------------",
        "Three window kinds, two platforms, and a leaf class for every pair.",
        "The X drawing code is written three times: in XWindow, XIconWindow",
        "and XTransientWindow. Change how X draws a rectangle and you must",
        "find all three - the compiler will not tell you which one you missed.",
        "",
        "3 window kinds x 2 platforms = 6 classes",
        "a third platform             = 9",
        "a fourth window kind         = 8",
        "",
        "--- and the platform cannot change --------------------------------------",
        "  window.platform = X",
        "There is no operation on this object that can move it to Presentation",
        "Manager. The platform is its class, chosen when the code was compiled.",
        "The only way to change it is to build a different object - and any",
        "state the original held goes with it.",
    ]


def test_solution_run() -> None:
    assert by(solution.platform_behind_an_implementor) == [
        "=" * 72,
        "GoF Bridge (p. 152) - the platform behind an implementor",
        "=" * 72,
        "",
        "--- one window kind, both platforms -------------------------------------",
        "",
        "IconWindow(.., x)             IconWindow(.., pm)",
        "+----------------------+     #======================#",
        "| +-+                  |     ! #=#                  !",
        "| +-+ readme.txt       |     ! #=# readme.txt       !",
        "|                      |     !                      !",
        "+----------------------+     #======================#",
        "",
        "--- another window kind, the same two platforms -------------------------",
        "",
        "TransientWindow(.., x)        TransientWindow(.., pm)",
        "+- Save as ------------+     #= Save as ============#",
        "|                      |     !                      !",
        "|                      |     !                      !",
        "|                      |     !                      !",
        "+----------------------+     #======================#",
        "",
        "One IconWindow class and one TransientWindow class produced all four",
        "pictures - and both would work on a third platform without being",
        "touched.",
        "",
        "3 window kinds + 2 platforms = 5 classes",
        "a third platform             = 6",
        "a fourth window kind         = 6",
        "",
        "--- the platform can change while the program runs ----------------------",
        "  window.platform    = X",
        "  window.imp = pm    = PM   (the same object)",
        "",
        "--- what each platform was actually asked to do -------------------------",
        "  PM  GpiBeginPath()",
        "  PM  GpiPolyLine(4 points)",
        "  PM  GpiEndPath()",
        "  PM  GpiBeginPath()",
        "  PM  GpiPolyLine(4 points)",
        "  PM  GpiEndPath()",
        '  PM  GpiCharStringAt(6,2,"readme.txt")',
        "",
        "  X   XDrawRectangle(0,0,24,5)",
        "  X   XDrawRectangle(2,1,3,2)",
        '  X   XDrawString(6,2,"readme.txt")',
        "",
        "The window asked for two rectangles and one string, both times.",
        "Presentation Manager has no rectangle call, so its implementor built",
        "each one from a polyline - seven calls against three. The window never",
        "found out, and could not have acted on it if it had.",
    ]
