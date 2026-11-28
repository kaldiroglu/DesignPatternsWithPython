"""GoF's own example (Design Patterns, pp. 315-316): a document that must break text into
lines, and the several algorithms for doing it. Every figure the slides quote about the
compositors is measured here.

The paragraph is GoF's own motivation, set in a 26-column measure. At that width the two
text algorithms give different lines. At most widths they do not, which is worth knowing
before choosing an example: a demonstration that works on only one input is not a
demonstration.
"""

import inspect

import pytest
from printed import by

from dev.kaldiroglu.strategy.gof import common, problem, solution
from dev.kaldiroglu.strategy.gof.common import MEASURE, PARAGRAPH, Component
from dev.kaldiroglu.strategy.gof.problem import Composition as NaiveComposition
from dev.kaldiroglu.strategy.gof.solution import (
    ArrayCompositor,
    Composition,
    Compositor,
    SimpleCompositor,
    TeXCompositor,
)


def paragraph() -> list[Component]:
    return [Component.word(word) for word in PARAGRAPH.split(" ")]


def document_with(compositor: Compositor) -> Composition:
    document = Composition(MEASURE, compositor)
    for component in paragraph():
        document.insert(component)
    return document


def test_two_algorithms_one_paragraph() -> None:
    """the same paragraph, two algorithms, two different sets of lines"""
    simple = document_with(SimpleCompositor()).repair()
    tex = document_with(TeXCompositor()).repair()

    # The same number of lines. The difference is where they break, which is the whole
    # argument for having more than one algorithm.
    assert MEASURE == 26
    assert len(simple) == 4
    assert len(tex) == 4
    assert simple.render() != tex.render()

    assert simple.render() == ["A document editor breaks a", "stream of text into lines",
                               "and there are many", "algorithms for it"]
    assert tex.render() == ["A document editor breaks", "a stream of text into",
                            "lines and there are many", "algorithms for it"]


def test_tex_evens_the_lines_out() -> None:
    """TeX reads the whole paragraph, so it leaves a smaller worst gap"""
    simple = document_with(SimpleCompositor()).repair()
    tex = document_with(TeXCompositor()).repair()

    # Greedy filling packs the first lines and leaves big gaps later; the global pass
    # spreads the free space. Measured, not described.
    assert simple.worst_slack == 8
    assert tex.worst_slack == 5
    assert tex.worst_slack < simple.worst_slack

    for layout in [simple, tex]:
        for i in range(len(layout)):
            assert layout.width_of(i) <= MEASURE, f"line {i} is wider than the measure"


def test_the_compositor_is_a_field() -> None:
    """the algorithm can be replaced on a document that already exists"""
    document = document_with(SimpleCompositor())
    assert document.compositor.name == "SimpleCompositor"
    before = document.repair().render()

    document.compositor = TeXCompositor()  # the same document

    assert document.compositor.name == "TeXCompositor"
    assert document.repair().render() != before


def test_the_third_algorithm_is_nothing_like_the_others() -> None:
    """ArrayCompositor ignores the measure entirely, and is still a Compositor"""
    rows = document_with(ArrayCompositor(6)).repair()

    # It counts components, not columns. Six to a row whatever they are, and the first row
    # comes out 33 wide in a 26-column measure, which neither text algorithm would ever
    # produce. A protocol designed around "fit text to a width" could not have held it.
    assert len(rows.lines[0]) == 6
    assert rows.width_of(0) == 33
    assert rows.width_of(0) > MEASURE
    assert isinstance(ArrayCompositor(6), Compositor)


def test_the_context_only_forwards() -> None:
    """the context forwards one call; the flag that chose the algorithm is gone"""
    naive_parameters = inspect.signature(NaiveComposition).parameters.values()

    # The naive class took a bool to choose between two built-in algorithms.
    assert any(parameter.annotation is bool for parameter in naive_parameters), \
        "the flag that chooses the algorithm"

    # The context takes a Compositor instead, and holds no bool at all.
    context_parameters = inspect.signature(Composition).parameters.values()
    assert any(parameter.annotation is Compositor for parameter in context_parameters)
    assert not any(parameter.annotation is bool for parameter in context_parameters)
    document = document_with(SimpleCompositor())
    assert not any(type(field) is bool for field in vars(document).values())


def test_the_designs_agree() -> None:
    """both designs lay the same paragraph out the same way"""
    fast = NaiveComposition(paragraph(), MEASURE, False).repair()
    quality = NaiveComposition(paragraph(), MEASURE, True).repair()

    assert document_with(SimpleCompositor()).repair().render() == fast.render()
    assert document_with(TeXCompositor()).repair().render() == quality.render()


def test_array_compositor_rejects_zero() -> None:
    """a row of no components is a mistake, and says so"""
    with pytest.raises(ValueError):
        ArrayCompositor(0)


def test_the_layout_run_prints_two_lines() -> None:
    """the layout run measures two lines in a 20-column measure"""
    assert by(common.show_layout) == [
        "A layout of 2 lines in a 20-column measure:",
        "  'A document editor' width 17, slack 3",
        "  'breaks lines' width 12, slack 8",
        "Worst slack, last line not counted: 3",
    ]


def test_the_problem_run_prints_both_flags() -> None:
    """the problem run lays the paragraph out once for each value of the flag"""
    assert by(problem.break_with_a_flag) == [
        "quality = false, worst slack 8:",
        "  |A document editor breaks a",
        "  |stream of text into lines",
        "  |and there are many",
        "  |algorithms for it",
        "quality = true, worst slack 5:",
        "  |A document editor breaks",
        "  |a stream of text into",
        "  |lines and there are many",
        "  |algorithms for it",
        "Both algorithms are private methods of the composition.",
        "A boolean set in the constructor chooses one.",
        "A third algorithm does not fit in a boolean.",
    ]


def test_the_solution_run_prints_three_compositors() -> None:
    """the solution run lays the paragraph out with three compositors on one composition"""
    assert by(solution.break_with_three_compositors) == [
        "SimpleCompositor, 4 lines:",
        "  |A document editor breaks a",
        "  |stream of text into lines",
        "  |and there are many",
        "  |algorithms for it",
        "TeXCompositor, 4 lines:",
        "  |A document editor breaks",
        "  |a stream of text into",
        "  |lines and there are many",
        "  |algorithms for it",
        "ArrayCompositor(6), 3 lines:",
        "  |A document editor breaks a stream",
        "  |of text into lines and there",
        "  |are many algorithms for it",
        "One composition, three algorithms, and the composition names none of them.",
    ]
