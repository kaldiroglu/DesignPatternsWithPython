"""The homework: the org chart and its sharing trap, the expression tree, and the survey
form with child management on the Component. What the three runs print.
"""

import dataclasses
import typing

import pytest
from printed import by

from dev.kaldiroglu.composite.hw import expression, org_chart, survey_form
from dev.kaldiroglu.composite.hw.expression import (
    Add,
    BinaryOperation,
    Divide,
    Number,
    Subtract,
    sample,
)
from dev.kaldiroglu.composite.hw.org_chart import Employee, IndividualContributor, Manager
from dev.kaldiroglu.composite.hw.survey_form import FormElement, Question, Section

# The expression tree


def test_evaluation_is_the_recursion() -> None:
    assert sample().evaluate() == pytest.approx(14.0)
    assert Add(Number(3), Number(4)).evaluate() == pytest.approx(7.0)
    assert Number(3).evaluate() == pytest.approx(3.0)


def test_the_text_shows_the_shape_of_the_tree() -> None:
    assert sample().to_text() == "(((3 + 4) * (10 - 2)) / 4)"
    assert Number(3).to_text() == "3"


def test_a_leaf_is_one_node_and_an_operation_is_itself_and_both_sides() -> None:
    assert Number(1).node_count == 1
    assert Add(Number(1), Number(2)).node_count == 3
    assert sample().node_count == 9


def test_a_sub_expression_can_be_replaced_by_a_number() -> None:
    simplified = Divide(Number(56), Number(4))

    assert simplified.evaluate() == pytest.approx(sample().evaluate())
    assert simplified.node_count == 3


def test_two_children_are_enough_for_a_composite() -> None:
    """a Composite needs components, not a list of any length"""
    assert [field.name for field in dataclasses.fields(BinaryOperation)] == ["left", "right"]


def test_a_node_that_cannot_answer_refuses() -> None:
    with pytest.raises(ZeroDivisionError) as raised:
        Divide(Number(1), Subtract(Number(5), Number(5))).evaluate()
    assert str(raised.value) == "division by zero in (1 / (5 - 5))"


# The org chart


@dataclasses.dataclass(frozen=True)
class Chart:
    cem: IndividualContributor
    engineering: Manager
    design: Manager
    chief: Manager


@pytest.fixture
def chart() -> Chart:
    cem = IndividualContributor("Cem", "designer", 80_000)
    engineering = (Manager("Deniz", "eng manager", 120_000)
                   .add(IndividualContributor("Ayse", "engineer", 90_000))
                   .add(IndividualContributor("Bora", "engineer", 85_000)))
    design = Manager("Ece", "design manager", 115_000).add(cem)
    chief = Manager("Fatma", "CTO", 180_000).add(engineering).add(design)
    return Chart(cem, engineering, design, chief)


def test_a_leaf_answers_for_itself_and_a_manager_for_the_tree(chart: Chart) -> None:
    assert chart.cem.headcount == 1
    assert chart.cem.total_cost == 80_000
    assert chart.engineering.headcount == 3
    assert chart.engineering.total_cost == 295_000
    assert chart.chief.headcount == 6
    assert chart.chief.total_cost == 670_000


def test_a_manager_counts_their_own_salary() -> None:
    """or the company has no chief"""
    alone = Manager("Solo", "manager", 100_000)
    assert alone.headcount == 1
    assert alone.total_cost == 100_000


def test_one_person_under_two_managers_is_counted_twice(chart: Chart) -> None:
    chart.engineering.add(chart.cem)  # Cem now reports to Ece and to Deniz

    assert chart.chief.headcount == 7, "the walk sees Cem twice"
    assert chart.chief.distinct_headcount == 6, "counting each object once gives the truth"
    assert chart.chief.total_cost == 750_000, "and his salary is paid twice"


def test_a_cycle_is_refused(chart: Chart) -> None:
    with pytest.raises(ValueError):
        chart.engineering.add(chart.chief)
    with pytest.raises(ValueError):
        chart.chief.add(chart.chief)


def test_a_client_never_asks_which_kind_of_employee_it_holds(chart: Chart) -> None:
    as_component: Employee = chart.engineering
    assert isinstance(chart.engineering, Employee)
    assert isinstance(chart.cem, Employee)
    assert "Ayse" in as_component.render()
    assert as_component.headcount == 3
    assert "add" not in typing.get_protocol_members(Employee)


# The survey form


def form() -> Section:
    return Section(
        "Course feedback",
        Section("About you",
                Question("Name", False, "Bora"),
                Question("Role", True, "engineer"),
                Question("Years of experience", True)),
        Section("The session",
                Question("Which solution was clearest?", True, "Composite"),
                Section("Exercises",
                        Question("Was the homework the right length?", True))))


def test_the_counts_roll_up_through_every_level() -> None:
    assert form().question_count == 5
    assert form().answered_count == 3


def test_validation_joins_lists_and_reaches_the_deepest_section() -> None:
    problems = form().validate()

    assert len(problems) == 2
    assert "required and unanswered: Years of experience" in problems
    assert "required and unanswered: Was the homework the right length?" in problems, (
        "three levels down")


def test_an_answered_form_has_nothing_to_report() -> None:
    assert Section("s", Question("q", True, "yes")).validate() == ()


def test_add_is_on_the_component_and_fails_on_a_question() -> None:
    """the transparent side: the client never tests a type, and this is what it costs"""
    assert "add" in typing.get_protocol_members(FormElement)
    with pytest.raises(TypeError, match="no children"):
        Question("q", False).add(Question("nested", False))


def test_a_section_cannot_contain_itself() -> None:
    section = Section("s")
    with pytest.raises(ValueError):
        section.add(section)


def test_rendering_marks_answered_unanswered_and_required() -> None:
    rendered = form().render()
    assert "[x]" in rendered
    assert "[ ] *" in rendered
    assert "            [ ] * Was the homework the right length?" in rendered.splitlines(), (
        "depth shows as indent")


# What the runs print


def test_org_chart_prints_the_trap() -> None:
    assert by(org_chart.two_managers) == [
        "Fatma — CTO (180000)",
        "    Deniz — eng manager (120000)",
        "        Ayse — engineer (90000)",
        "        Bora — engineer (85000)",
        "    Ece — design manager (115000)",
        "        Cem — designer (80000)",
        "",
        "headcount  6",
        "total cost 670000",
        "engineering only: 3 people, 295000",
        "",
        "Now the part a tree cannot express. Cem is a designer who also",
        "works permanently inside the engineering team, so he reports to",
        "both Ece and Deniz.",
        "",
        "headcount now          7  <- Cem counted twice",
        "distinct headcount     6  <- the true number",
        "total cost now         750000  <- and his salary paid twice",
        "",
        "Nothing threw. Nothing warned. The structure is now a graph and",
        "every roll-up over it silently over-counts.",
        "",
        "A cycle is caught, because that one hangs the program:",
        "  rejected: that would make a cycle: Fatma already manages Deniz",
    ]


def test_expression_prints_the_value_and_the_refusal() -> None:
    assert by(expression.evaluate_the_tree) == [
        "expression : (((3 + 4) * (10 - 2)) / 4)",
        "value      : 14.0",
        "nodes      : 9",
        "",
        "A leaf and an operation are the same type to the client, so a",
        "sub-expression can be swapped for a number and nothing above it",
        "notices:",
        "  (56 / 4) = 14.0",
        "  same answer, 3 nodes instead of 9",
        "",
        "And a node that cannot answer says so, loudly:",
        "  division by zero in (1 / (5 - 5))",
    ]


def test_survey_form_prints_the_form_and_the_price() -> None:
    assert by(survey_form.fill_in_the_form) == [
        "Course feedback",
        "    About you",
        "        [x]   Name",
        "        [x]   Role",
        "        [ ] * Years of experience",
        "    The session",
        "        [x]   Which solution was clearest?",
        "        [ ]   What should we cut?",
        "        Exercises",
        "            [ ] * Was the homework the right length?",
        "            [ ]   Anything else?",
        "",
        "3 of 7 answered",
        "",
        "validation problems, gathered from the whole tree:",
        "  - required and unanswered: Years of experience",
        "  - required and unanswered: Was the homework the right length?",
        "",
        "Every element above was handled through FormElement. Nothing asked",
        "whether it held a section or a question, at any depth.",
        "",
        "That is what transparency buys. Here is what it costs:",
        "  a question has no children: Name",
        "  ...and the type checker accepted that line without complaint.",
    ]
