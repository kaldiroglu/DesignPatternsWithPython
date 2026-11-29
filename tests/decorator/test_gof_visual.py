"""GoF's text view of the Motivation, p. 175, by subclassing and by decorating: each design
draws what it promises, both draw the same pictures, and the difference is what the next
embellishment costs.
"""

import inspect

import pytest
from printed import by, tidy_code_of

from dev.kaldiroglu.decorator.gof import visual_problem, visual_solution
from dev.kaldiroglu.decorator.gof.canvas import Canvas
from dev.kaldiroglu.decorator.gof.visual_problem import (
    BorderedScrolledTextView,
    BorderedTextView,
    ScrolledBorderedTextView,
    ScrolledTextView,
)
from dev.kaldiroglu.decorator.gof.visual_solution import (
    BorderDecorator,
    Decorator,
    ScrollDecorator,
    TextView,
    VisualComponent,
    render,
)

TEXT = "hello there"

BORDER = "+-----+\n|hello|\n|there|\n+-----+"
SCROLL = "hello^\ntherev"
SCROLL_INSIDE = "+------+\n|hello^|\n|therev|\n+------+"
SCROLL_OUTSIDE = "+-----+^\n|hello|#\n|there|#\n+-----+v"
BORDER_TWICE = "+-------+\n|+-----+|\n||hello||\n||there||\n|+-----+|\n+-------+"


def text() -> TextView:
    return TextView(5, 2, TEXT)


def _classes_of(module: object) -> list[type]:
    return [value for value in vars(module).values()
            if inspect.isclass(value) and value.__module__ == module.__name__]  # type: ignore[attr-defined]


# By subclassing


def test_each_subclass_draws_what_its_name_promises() -> None:
    """problem: each subclass draws what its name promises"""
    assert visual_problem.render(BorderedTextView(5, 2, TEXT)) == BORDER
    assert visual_problem.render(ScrolledTextView(5, 2, TEXT)) == SCROLL


def test_each_order_needs_a_subclass_of_its_own() -> None:
    """problem: two embellishments in two orders need two more subclasses, and they look
    different"""
    assert visual_problem.render(BorderedScrolledTextView(5, 2, TEXT)) == SCROLL_INSIDE
    assert visual_problem.render(ScrolledBorderedTextView(5, 2, TEXT)) == SCROLL_OUTSIDE


def test_an_embellishment_is_fixed_when_the_view_is_made() -> None:
    """problem: an embellishment cannot be added to a view that already exists; it comes
    with the class"""
    plain = visual_problem.TextView(5, 2, TEXT)
    bordered = BorderedTextView(5, 2, TEXT)

    assert (plain.width, bordered.width) == (5, 7)
    assert not hasattr(plain, "component")  # nothing to wrap, and nothing to swap


def test_the_scrollbar_is_written_twice() -> None:
    """problem: the scrollbar drawing is written out in two classes; the third view with a
    scrollbar inherits one of them"""
    owners = [cls for cls in _classes_of(visual_problem) if "_draw_scrollbar" in vars(cls)]

    assert owners == [ScrolledTextView, BorderedScrolledTextView]
    assert "_draw_scrollbar" not in vars(ScrolledBorderedTextView)
    assert tidy_code_of(ScrolledTextView._draw_scrollbar) == \
        tidy_code_of(BorderedScrolledTextView._draw_scrollbar)


# By decorating


def test_one_decorator_adds_one_thing() -> None:
    """solution: a decorator alone adds exactly one responsibility"""
    assert render(BorderDecorator(text())) == BORDER
    assert render(ScrollDecorator(text())) == SCROLL


def test_the_order_is_chosen_where_the_chain_is_built() -> None:
    """solution: the same two decorators in two orders give two pictures, with no new class"""
    assert render(BorderDecorator(ScrollDecorator(text()))) == SCROLL_INSIDE
    assert render(ScrollDecorator(BorderDecorator(text()))) == SCROLL_OUTSIDE


def test_a_property_twice() -> None:
    """GoF consequence 1 (more flexibility than static inheritance): a responsibility can be
    added twice"""
    assert render(BorderDecorator(BorderDecorator(text()))) == BORDER_TWICE


def test_a_decorator_is_added_when_the_program_runs() -> None:
    """solution: responsibilities are attached to an object that already exists"""
    component = text()
    user_wants_scrolling = True
    shown: VisualComponent = ScrollDecorator(component) if user_wants_scrolling else component

    assert shown.width == 6
    assert component.width == 5  # the original is untouched


def test_the_decorated_view_is_another_object() -> None:
    """GoF consequence 3 (a decorator and its component aren't identical)"""
    component = text()
    decorated = BorderDecorator(component)

    assert decorated is not component
    assert decorated.component is component


def test_the_component_keeps_no_data() -> None:
    """GoF implementation issue 3 (keeping Component classes lightweight): the Component
    holds no data"""
    with pytest.raises(TypeError):
        VisualComponent()  # type: ignore[misc]
    assert not [name for name in vars(VisualComponent)
                if name in {"_text", "_component", "_cells"}]
    assert isinstance(text(), VisualComponent)
    assert isinstance(BorderDecorator(text()), VisualComponent)
    assert not isinstance(Canvas(1, 1), VisualComponent)


# Both designs


def test_both_designs_draw_the_scrollbar_inside_alike() -> None:
    """subclassing and decorating draw the same picture, scrollbar inside"""
    assert visual_problem.render(BorderedScrolledTextView(5, 2, TEXT)) == \
        render(BorderDecorator(ScrollDecorator(text())))


def test_both_designs_draw_the_scrollbar_outside_alike() -> None:
    """subclassing and decorating draw the same picture, scrollbar outside"""
    assert visual_problem.render(ScrolledBorderedTextView(5, 2, TEXT)) == \
        render(ScrollDecorator(BorderDecorator(text())))


def test_what_a_third_embellishment_costs() -> None:
    """the difference is what a third embellishment costs: eleven more classes against one"""
    problem_classes = len(_classes_of(visual_problem))
    solution_classes = len([cls for cls in _classes_of(visual_solution)
                            if cls is TextView or issubclass(cls, Decorator)])

    assert problem_classes == visual_problem.classes_for_every_order(2) == 5
    assert solution_classes == 4  # the view, the Decorator, and one class per embellishment
    assert visual_problem.classes_for_every_order(3) - problem_classes == 11

    class ShadowDecorator(Decorator):
        """A third embellishment: one new class, and nothing else edited."""

        @property
        def height(self) -> int:
            return self.component.height + 1

        def draw(self, canvas: Canvas, x: int, y: int) -> None:
            self.component.draw(canvas, x, y)
            canvas.text(x, y + self.component.height, "~" * self.width)

    assert render(ShadowDecorator(BorderDecorator(ScrollDecorator(text())))) == \
        SCROLL_INSIDE + "\n~~~~~~~~"
    assert render(BorderDecorator(ShadowDecorator(text()))) == \
        "+-----+\n|hello|\n|there|\n|~~~~~|\n+-----+"


# What the runs print


def test_visual_problem_one_subclass_per_combination_prints_the_slide() -> None:
    """the four subclasses' pictures"""
    assert by(visual_problem.one_subclass_per_combination) == [
        "--- problem: one subclass per combination -------------------------------",
        "",
        "BorderedTextView(...)",
        "+------------------------------+",
        "|A decorator conforms to the   |",
        "|interface of the component it |",
        "|decorates.                    |",
        "|                              |",
        "+------------------------------+",
        "",
        "ScrolledTextView(...)",
        "A decorator conforms to the   ^",
        "interface of the component it #",
        "decorates.                    #",
        "                              v",
        "",
        "BorderedScrolledTextView(...)",
        "+-------------------------------+",
        "|A decorator conforms to the   ^|",
        "|interface of the component it #|",
        "|decorates.                    #|",
        "|                              v|",
        "+-------------------------------+",
        "",
        "ScrolledBorderedTextView(...)",
        "+------------------------------+^",
        "|A decorator conforms to the   |#",
        "|interface of the component it |#",
        "|decorates.                    |#",
        "|                              |#",
        "+------------------------------+v",
        "Four subclasses for two embellishments, and the scrollbar is written out",
        "twice. A third embellishment would need eleven more classes.",
    ]


def test_visual_solution_two_decorators_prints_the_slide() -> None:
    """the three chains' pictures"""
    assert by(visual_solution.two_decorators) == [
        "--- solution: two decorators, composed ----------------------------------",
        "",
        "BorderDecorator(ScrollDecorator(text))",
        "+------+",
        "|hello^|",
        "|therev|",
        "+------+",
        "",
        "ScrollDecorator(BorderDecorator(text))",
        "+-----+^",
        "|hello|#",
        "|there|#",
        "+-----+v",
        "",
        "BorderDecorator(BorderDecorator(text))",
        "+-------+",
        "|+-----+|",
        "||hello||",
        "||there||",
        "|+-----+|",
        "+-------+",
        "",
        "Two decorator classes, three chains, three pictures.",
    ]


def test_both_designs_prints_a_title_and_the_two_runs() -> None:
    """GoF's Motivation both ways: a title with the page, then each design's run"""
    rule = "=" * 72

    assert by(visual_solution.both_designs) == [
        rule, "GoF Motivation (p. 175) — a TextView with a border and a scrollbar", rule, "",
        *by(visual_problem.one_subclass_per_combination), "",
        *by(visual_solution.two_decorators),
    ]
