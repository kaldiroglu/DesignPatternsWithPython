"""GoF implementation issue 4 (changing the skin of an object versus changing its guts),
pp. 179-180, on GoF's border: a decorator that chooses its style with a `match`, and the same
decorator holding a strategy.
"""

import inspect

import pytest
from printed import tidy_code_of

from dev.kaldiroglu.decorator.gof import skin_and_guts, visual_solution
from dev.kaldiroglu.decorator.gof.canvas import Canvas
from dev.kaldiroglu.decorator.gof.skin_and_guts import (
    BorderStyle,
    DashedBorder,
    SolidBorder,
    Style,
    StyledBorderDecorator,
    SwitchingBorderDecorator,
    ThickBorder,
)
from dev.kaldiroglu.decorator.gof.visual_solution import TextView, render

CONCRETE_STYLES = ("SolidBorder", "DashedBorder", "ThickBorder")


def view() -> TextView:
    return TextView(5, 1, "hello")


@pytest.mark.parametrize(("style", "strategy"), [
    (Style.SOLID, SolidBorder()), (Style.DASHED, DashedBorder()), (Style.THICK, ThickBorder())])
def test_both_designs_draw_the_same(style: Style, strategy: BorderStyle) -> None:
    """the two designs draw exactly the same thing, for every style"""
    assert render(SwitchingBorderDecorator(view(), style)) == \
        render(StyledBorderDecorator(view(), strategy))


def test_the_three_styles_differ() -> None:
    """the three styles are three different pictures"""
    pictures = [render(StyledBorderDecorator(view(), style))
                for style in (SolidBorder(), DashedBorder(), ThickBorder())]

    assert pictures == ["+-----+\n|hello|\n+-----+",
                        "+- - -+\n|hello|\n+- - -+",
                        "#######\n#hello#\n#######"]
    assert len(set(pictures)) == 3


def test_a_fourth_style_needs_no_edit_to_the_decorator() -> None:
    """a fourth style is a new class, and StyledBorderDecorator is not touched"""

    class DottedBorder:
        def stroke(self, canvas: Canvas, x: int, y: int, width: int, height: int) -> None:
            for i in range(width):
                canvas.put(x + i, y, ".")
                canvas.put(x + i, y + height - 1, ".")
            for i in range(height):
                canvas.put(x, y + i, ".")
                canvas.put(x + width - 1, y + i, ".")

    assert render(StyledBorderDecorator(view(), DottedBorder())) == ".......\n.hello.\n......."
    assert isinstance(DottedBorder(), BorderStyle)
    assert len(Style) == 3  # the switching design would need a fourth member and a fourth case


def test_the_styled_decorator_names_no_concrete_style() -> None:
    """StyledBorderDecorator depends on BorderStyle only; the switching one names its own
    styles"""
    styled = tidy_code_of(StyledBorderDecorator)
    switching = tidy_code_of(SwitchingBorderDecorator)

    assert not [name for name in CONCRETE_STYLES if name in styled]
    assert "match" not in styled.split()
    assert inspect.signature(StyledBorderDecorator).parameters["style"].annotation is BorderStyle
    assert inspect.signature(SwitchingBorderDecorator).parameters["style"].annotation is Style
    assert [f"case Style.{member.name}:" in switching for member in Style] == [True] * 3


def test_the_wrapped_view_knows_nothing_of_borders() -> None:
    """the component is still unaware: the skin half is unchanged"""
    code = tidy_code_of(TextView)
    from_skin_and_guts = [name for name, value in vars(visual_solution).items()
                          if value is skin_and_guts
                          or getattr(value, "__module__", None) == skin_and_guts.__name__]

    assert not from_skin_and_guts
    for name in ("BorderStyle", "Style", "stroke", *CONCRETE_STYLES):
        assert name not in code
