"""Shapes on a canvas: one call answers for a whole tree, child management is on the canvas
only, and what the runs print.
"""

import typing

import pytest
from printed import by

from dev.kaldiroglu.composite.graphic import shapes
from dev.kaldiroglu.composite.graphic.shapes import (
    Canvas,
    Circle,
    CompositeGraphic,
    Graphic,
    Triangle,
    sample_display,
)


def test_a_shape_is_one_and_a_canvas_is_the_sum_of_its_tree() -> None:
    assert Circle("c", "Red").shape_count == 1
    assert sample_display().display.shape_count == 5  # three shapes, and a logo of two


def test_a_canvas_inside_a_canvas_is_just_another_graphic() -> None:
    outer, middle, inner = Canvas("outer", "White"), Canvas("middle", "White"), Canvas(
        "inner", "White")
    inner.add_graphic(Circle("c", "Red"))
    middle.add_graphic(inner)
    outer.add_graphic(middle)

    assert outer.shape_count == 1  # depth costs nothing
    inner.add_graphic(Triangle("t", "Blue"))
    assert outer.shape_count == 2  # and the change is seen at the top


def test_one_call_reaches_every_shape_at_any_depth() -> None:
    drawn = by(sample_display().display.draw)

    assert "Drawing a circle: Red Circle" in drawn
    assert "Drawing a triangle: Triangle" in drawn  # two levels down
    assert sum(line.startswith("Drawing a") for line in drawn) == 5


def test_the_listing_recurses() -> None:
    """a canvas inside a canvas lists its contents, one indent deeper"""
    listed = by(sample_display().display.list_graphic)

    assert 'Canvas "Logo", White' in [line.strip() for line in listed]
    assert '        Triangle "Triangle", Yellow' in listed, "a nested canvas shows its contents"


def test_child_management_is_not_on_the_component() -> None:
    """the safe side: a circle has no add_graphic, and only a canvas is a CompositeGraphic"""
    assert "add_graphic" not in typing.get_protocol_members(Graphic)
    assert "add_graphic" in typing.get_protocol_members(CompositeGraphic)
    assert not isinstance(Circle("c", "Red"), CompositeGraphic)
    assert isinstance(Canvas("d", "White"), CompositeGraphic)
    assert isinstance(Circle("c", "Red"), Graphic)
    with pytest.raises(AttributeError):
        Circle("c", "Red").add_graphic(Circle("d", "Blue"))  # type: ignore[attr-defined]


def test_the_children_handed_out_cannot_change_the_canvas() -> None:
    display = sample_display().display

    assert isinstance(display.graphics, tuple)
    with pytest.raises(AttributeError):
        display.graphics.clear()  # type: ignore[attr-defined]
    assert display.shape_count == 5


def test_removing_a_child_changes_what_the_tree_reports() -> None:
    display = Canvas("d", "White")
    circle = Circle("c", "Red")
    display.add_graphic(circle)
    assert display.shape_count == 1

    display.remove_graphic(circle)
    assert display.shape_count == 0
    assert len(display) == 0


# What the runs print

DRAWN = [
    "Drawing canvas: Display",
    "Drawing a circle: Red Circle",
    "Drawing a circle: Blue Circle",
    "Drawing an ellipse: Black Ellipse",
    "Drawing canvas: Logo",
    "Drawing a triangle: Triangle",
    "Drawing a rectangle: Rectangle",
]


def test_draw_prints_the_listing_then_the_drawing() -> None:
    assert by(shapes.draw) == [
        'Canvas "Display", Light Green',
        '    Circle "Red Circle", Red',
        '    Circle "Blue Circle", Blue',
        '    Ellipse "Black Ellipse", Black',
        '    Canvas "Logo", White',
        '        Triangle "Triangle", Yellow',
        '        Rectangle "Rectangle", Green',
        "****************",
        *DRAWN,
        "****************",
    ]


def test_shape_count_prints_three_counts() -> None:
    assert by(shapes.shape_count) == [
        "shapes on the display: 5",
        "shapes in the logo   : 2",
        "a single circle      : 1",
        "  The client asked one object. Five shapes answered, two of them",
        "  a level down, and nobody wrote a loop.",
    ]


def test_safety_prints_the_drawing_and_the_price() -> None:
    assert by(shapes.safety) == [
        *DRAWN,
        "5",
        "",
        "A leaf cannot be given children, and the type checker says so:",
        '    Circle("c", "Red").add_graphic(..)   is a type error',
        "That is the safety this package chose. Its price is that a client",
        "building a tree must hold CompositeGraphic, not Graphic.",
    ]
