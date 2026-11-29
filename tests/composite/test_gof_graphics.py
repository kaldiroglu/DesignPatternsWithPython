"""GoF's graphics (Motivation, p. 163): a leaf and a picture share one type, a picture holds
pictures to any depth, and a leaf refuses the child operations when the program runs.
"""

import pytest
from printed import by, tidy_code_of

from dev.kaldiroglu.composite.gof import graphics
from dev.kaldiroglu.composite.gof.graphics import (
    Graphic,
    Line,
    Picture,
    Point,
    Rectangle,
    Text,
    sample_drawing,
)


def count_nodes(graphic: Graphic) -> int:
    return 1 + sum(count_nodes(child) for child in graphic)


def test_a_leaf_and_a_picture_are_both_graphics() -> None:
    mixed: list[Graphic] = [Line(10), Picture("empty"), Text("hi")]

    drawn = by(lambda: [graphic.draw(Point(0, 0)) for graphic in mixed])

    assert len(drawn) == len(mixed)  # each one drew, and the client tested no type


def test_pictures_nest_to_any_depth() -> None:
    innermost = Line(5)
    level3 = Picture("level3")
    level3.add(innermost)
    level2 = Picture("level2")
    level2.add(level3)
    level1 = Picture("level1")
    level1.add(level2)

    assert level1.get_child(0).get_child(0).get_child(0) is innermost


def test_a_picture_reports_its_children_and_a_leaf_none() -> None:
    picture = Picture("drawing")
    rectangle = Rectangle(3, 4)
    picture.add(rectangle)

    assert picture.children == (rectangle,)
    assert picture.is_composite

    leaf: Graphic = Text("leaf")
    assert leaf.children == ()
    assert not leaf.is_composite


def test_remove_takes_a_child_out() -> None:
    picture = Picture("drawing")
    line = Line(1)
    picture.add(line)
    picture.remove(line)

    assert picture.children == ()


def test_a_leaf_refuses_the_child_operations() -> None:
    """the price of transparency"""
    leaf: Graphic = Line(1)

    with pytest.raises(TypeError):
        leaf.add(Line(2))
    with pytest.raises(TypeError):
        leaf.remove(Line(2))
    with pytest.raises(TypeError):
        leaf.get_child(0)


def test_a_walk_needs_no_concrete_type() -> None:
    assert count_nodes(sample_drawing()) == 6  # 2 pictures and 4 primitives
    assert "isinstance(" not in tidy_code_of(Picture.draw)


def test_the_run_draws_the_tree_and_refuses_an_add() -> None:
    assert by(graphics.draw_the_tree) == [
        "--- Drawing the whole tree with one call ---",
        'Picture "drawing" drawing 3 child graphic(s) at (0, 0):',
        "Line of length 100 drawn at (0, 0)",
        'Text "Composite" drawn at (0, 0)',
        'Picture "logo" drawing 2 child graphic(s) at (0, 0):',
        "Rectangle 40x20 drawn at (0, 0)",
        "Line of length 40 drawn at (0, 0)",
        "",
        "--- The client treats a leaf exactly the same way ---",
        'Text "a lone leaf" drawn at (5, 5)',
        "",
        "--- Transparency has a price: leaves reject child operations ---",
        "Rejected as expected: Text is a leaf and cannot contain children",
    ]
