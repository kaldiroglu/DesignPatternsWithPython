"""Shapes on two devices, and the basic example: the four roles with no story around them.

The drawer offers primitive operations and the shape builds its drawing from them. One
test keeps it so: it fails on the day a primitive names a shape.
"""

import inspect
from typing import get_protocol_members

from printed import by, held_by

from dev.kaldiroglu.bridge.basic import problem as basic_problem
from dev.kaldiroglu.bridge.basic import pattern as basic_pattern
from dev.kaldiroglu.bridge.shape import problem, solution
from dev.kaldiroglu.bridge.shape.solution import (
    AbstractShapeDrawer,
    Circle,
    MacOSDrawer,
    Rectangle,
    Shape,
    ShapeDrawer,
    Triangle,
    XWindowsDrawer,
)


def classes_of(module: object) -> list[type]:
    return [value for value in vars(module).values()
            if isinstance(value, type) and value.__module__ == getattr(module, "__name__")]


# Shapes


def test_one_shape_two_devices() -> None:
    """one shape over two devices: the device decides how, not what"""
    mac, x = MacOSDrawer(), XWindowsDrawer()

    by(Circle("c", mac, 50, 50, 20).draw)
    by(Circle("c", x, 50, 50, 20).draw)

    assert len(mac.calls) == 1
    assert len(x.calls) == 16 == XWindowsDrawer.SEGMENTS
    assert mac.calls[0].startswith("arc")
    assert all(call.startswith("line") for call in x.calls)


def test_the_device_can_change_on_a_live_shape() -> None:
    """the same shape object moves between devices while the program runs"""
    mac, x = MacOSDrawer(), XWindowsDrawer()
    circle = Circle("c", mac, 50, 50, 20)

    by(circle.draw)
    assert len(mac.calls) == 1

    circle.drawer = x
    by(circle.draw)
    assert len(x.calls) == 16
    assert len(mac.calls) == 1


def test_every_shape_builds_from_primitives() -> None:
    """each shape builds its drawing from the primitive operations its own way"""
    mac = MacOSDrawer()

    by(Rectangle("r", mac, 10, 10, 40, 20).draw)
    assert len(mac.calls) == 4

    mac.reset_calls()
    by(Triangle("t", mac, 0, 0, 20, 0, 10, 15).draw)
    assert len(mac.calls) == 3

    mac.reset_calls()
    by(Circle("c", mac, 0, 0, 5).erase)
    assert len(mac.calls) == 1
    assert mac.calls[0].startswith("clear")


def test_a_new_shape_costs_one_class() -> None:
    """adding a shape cost one class, and no drawer changed: the drawer has three primitive
    operations, and every shape is a Shape"""
    assert len(get_protocol_members(ShapeDrawer)) == 3
    assert all(issubclass(each, Shape) for each in (Circle, Rectangle, Triangle))
    assert isinstance(MacOSDrawer(), ShapeDrawer) and isinstance(XWindowsDrawer(), ShapeDrawer)


def test_no_primitive_names_a_shape() -> None:
    """no primitive operation names a shape"""
    shape_words = ("circle", "rectangle", "triangle", "square", "shape")

    for member in get_protocol_members(ShapeDrawer):
        assert not any(word in member for word in shape_words), (
            f"ShapeDrawer.{member} names a shape, so a new shape would change every drawer")


def test_the_problem_binds_the_device_to_the_class() -> None:
    """the design without the pattern binds the device to the class: two classes for one
    shape, and nothing that holds a device"""
    mac_circle = problem.CircleMacOS("c")
    x_circle = problem.CircleXWindows("c")

    assert type(mac_circle) is not type(x_circle)
    assert held_by(mac_circle) == ["c"]
    assert not hasattr(problem.Shape, "drawer")


def test_the_problem_counts_come_from_its_classes() -> None:
    """the problem run's figures: 3 kinds, 6 leaf classes, 4 abstract ones; and the 3
    shapes + 2 drawers it says the solution needs"""
    classes = classes_of(problem)
    abstract = [each for each in classes if inspect.isabstract(each)]
    leaves = [each for each in classes if not inspect.isabstract(each)]

    assert (len(abstract), len(leaves)) == (4, 6)
    assert len(Shape.__subclasses__()) == 3
    drawers = [each for each in classes_of(solution)
               if issubclass(each, AbstractShapeDrawer) and not inspect.isabstract(each)]
    assert len(drawers) == 2


# The basic example


def test_m_plus_n() -> None:
    """every refinement works with every implementation, from four classes"""
    refinements = basic_pattern.AnAbstraction.__subclasses__()
    implementations = [each for each in classes_of(basic_pattern)
                       if each is not basic_pattern.AnAbstractionImplementation
                       and callable(getattr(each, "doing_it", None))]

    assert len(refinements) + len(implementations) == 4
    assert len(refinements) * len(implementations) == 4  # equal only at 2 x 2


def test_m_times_n() -> None:
    """the design without the pattern needs a class for every pair: four leaves plus the
    two refinements they inherit, six against four"""
    refinements = basic_problem.AnAbstraction.__subclasses__()
    leaves = [leaf for refinement in refinements for leaf in refinement.__subclasses__()]

    assert len(leaves) == 4
    assert len(leaves) + len(refinements) == 6


def test_held_against_inherited() -> None:
    """in the Bridge the refinement holds an implementation; without it, the refinement is
    the implementation's base class"""
    implementation = basic_pattern.AConcreteImplementation1()
    assert held_by(basic_pattern.ASubAbstraction(implementation)) == [implementation]

    assert vars(basic_problem.ASubAbstraction()) == {}
    assert issubclass(basic_problem.AConcreteImplementation1, basic_problem.ASubAbstraction)


def test_the_implementor_name_is_spelled_correctly() -> None:
    """the Implementor's name is spelled correctly"""
    name = basic_pattern.AnAbstractionImplementation.__name__

    assert name == "AnAbstractionImplementation"
    assert "Abstration" not in name


# What the runs print


def test_shape_problem_run() -> None:
    assert by(problem.every_shape) == [
        "Every shape the editor can draw, one class each:",
        "circle (CircleMacOS)",
        "CircleMacOS: Drawing a circle.",
        "circle (CircleXWindows)",
        "XWindows: Drawing a circle.",
        "rectangle (RectangleMacOS)",
        "MacOS: Drawing a rectangle.",
        "rectangle (RectangleXWindows)",
        "XWindows: Drawing a rectangle.",
        "triangle (TriangleMacOS)",
        "  MacOS: drawing a triangle.",
        "triangle (TriangleXWindows)",
        "  XWindows: drawing a triangle.",
        "",
        "What this design cannot do:",
        "  move a shape to another device after it exists",
        "                              no method, and no way to write one",
        "  add a device                one new class per shape kind",
        "  add a shape kind            one new class per device",
        "",
        "The device is the class. An object cannot change its class, so a",
        "CircleMacOS is a MacOS circle for as long as it lives.",
        "",
        "3 kinds x 2 devices = 6 leaf classes, plus 4 abstract ones.",
        "shape.solution covers the same ground with 3 shapes + 2 drawers.",
    ]


def test_shape_solution_run() -> None:
    arc = ["(70,50) -> (69,57)", "(69,57) -> (64,64)", "(64,64) -> (58,68)",
           "(58,68) -> (50,70)", "(50,70) -> (43,69)", "(43,69) -> (36,64)",
           "(36,64) -> (32,58)", "(32,58) -> (30,50)", "(30,50) -> (31,43)",
           "(31,43) -> (36,36)", "(36,36) -> (42,32)", "(42,32) -> (50,30)",
           "(50,30) -> (57,31)", "(57,31) -> (64,36)", "(64,36) -> (68,42)",
           "(68,42) -> (70,50)"]
    assert by(solution.one_circle_two_devices) == [
        "A circle on MacOS:",
        "  MacOS: arc r=20 from 0 sweep 360",
        "  -> 1 device call(s)",
        "",
        "The same circle object, moved to XWindows at run time:",
        *(f"  XWindows: line {segment}" for segment in arc),
        "  -> 16 device call(s), because XWindows has no arc",
        "",
        "A rectangle, then a triangle, both on MacOS:",
        "  MacOS: line (10,10) -> (50,10)",
        "  MacOS: line (50,10) -> (50,30)",
        "  MacOS: line (50,30) -> (10,30)",
        "  MacOS: line (10,30) -> (10,10)",
        "  MacOS: line (0,0) -> (20,0)",
        "  MacOS: line (20,0) -> (10,15)",
        "  MacOS: line (10,15) -> (0,0)",
        "  -> 7 device call(s): 4 lines + 3 lines",
        "",
        "Triangle was added after both drawers were written.",
        "Neither drawer changed. That is what m + n buys.",
    ]


def test_basic_problem_run() -> None:
    assert by(basic_problem.every_combination) == [
        "ASubAbstraction, implementation 1: I am doing it!",
        "ASubAbstraction, implementation 2: I am doing it!",
        "AnotherSubAbstraction, implementation 1: I am doing it!",
        "AnotherSubAbstraction, implementation 2: I am doing it!",
        "",
        "2 refinements x 2 implementations = 4 leaf classes,",
        "plus the 2 refinements themselves = 6.",
        "A third implementation costs 2 more. basic.pattern would cost 1.",
    ]


def test_basic_solution_run() -> None:
    assert by(basic_pattern.every_combination) == [
        "ASubAbstraction: I am the first refinement.",
        "  AConcreteImplementation1: I am doing it!",
        "AnotherSubAbstraction: I am the second refinement.",
        "  AConcreteImplementation1: I am doing it!",
        "  AConcreteImplementation1: I am doing it!",
        "ASubAbstraction: I am the first refinement.",
        "  AConcreteImplementation2: I am doing it!",
        "AnotherSubAbstraction: I am the second refinement.",
        "  AConcreteImplementation2: I am doing it!",
        "  AConcreteImplementation2: I am doing it!",
        "",
        "2 abstractions + 2 implementations = 4 classes, 4 combinations.",
        "basic.problem needs 6 classes for the same four combinations.",
    ]
