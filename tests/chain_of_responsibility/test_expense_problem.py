"""The designs without the pattern, on the six expenses the slides use. Elif leads the team
(1,000), Burak manages (10,000), Cem directs (50,000), Deniz is the CFO (200,000).
"""

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.chain_of_responsibility.expense import (
    approver_chain,
    limit_table,
    one_method,
    skipping_table,
)
from dev.kaldiroglu.chain_of_responsibility.expense.approver_chain import (
    Cfo,
    Director,
    Manager,
    TeamLead,
)
from dev.kaldiroglu.chain_of_responsibility.expense.common import Expense, six_expenses
from dev.kaldiroglu.chain_of_responsibility.expense.limit_table import FOUR_LIMITS, LimitTable
from dev.kaldiroglu.chain_of_responsibility.expense.skipping_table import SkippingLimitTable

NAMES = ("Elif", "Burak", "Cem", "Deniz")

THE_RULE_SAYS = [
    "approved by Elif",
    "approved by Burak",
    "approved by Cem",
    "approved by Cem",
    "approved by Deniz",
    "no one may approve it",
]
"""What the rule says for the six expenses: never your own, never above your limit."""


def test_stage_one_is_correct() -> None:
    """stage one keeps the rule for all six expenses"""
    assert [one_method.approve(expense) for expense in six_expenses()] == THE_RULE_SAYS


def test_stage_one_names_everyone() -> None:
    """stage one writes every approver's name in one function"""
    code = tidy_code_of(one_method.approve)

    for name in NAMES:
        assert count_of(code, name) == 2, f"{name} is in the condition and in the answer"


def test_stage_one_repeats_the_rule_in_every_branch() -> None:
    """stage one repeats the own-expense rule in every one of its four branches"""
    code = tidy_code_of(one_method.approve)

    assert count_of(code, 'return "approved by ') == 4, "four branches"
    assert count_of(code, "submitter !=") == 4, "the rule in each branch"


def test_stage_two_is_correct() -> None:
    """stage two keeps the rule for all six expenses"""
    lead = TeamLead()

    assert [lead.approve(expense) for expense in six_expenses()] == THE_RULE_SAYS


def test_stage_two_copies_the_rule_into_every_class() -> None:
    """stage two copies the own-expense rule into each of its four classes"""
    for approver in (TeamLead, Manager, Director, Cfo):
        assert count_of(tidy_code_of(approver), "expense.submitter !=") == 1, approver.__name__


def test_stage_two_fixes_the_order() -> None:
    """in stage two each approver creates the next one by class, so the order is fixed in
    code
    """
    assert count_of(tidy_code_of(TeamLead), "Manager()") == 1
    assert count_of(tidy_code_of(Manager), "Director()") == 1
    assert count_of(tidy_code_of(Director), "Cfo()") == 1
    cfo = tidy_code_of(Cfo)
    for other in (TeamLead, Manager, Director):
        assert count_of(cfo, other.__name__) == 0, other.__name__


def test_stage_three_has_no_names() -> None:
    """stage three has no names in its code: the names are rows given at startup"""
    code = tidy_code_of(LimitTable)

    for name in NAMES:
        assert count_of(code, name) == 0, name
    assert count_of(code, "submitter") == 0, "it chooses by amount alone"


def test_stage_three_breaks_the_rule() -> None:
    """stage three chooses by amount alone: Burak approves his own 5,000 and Cem his own
    30,000
    """
    table = LimitTable(FOUR_LIMITS)

    assert [table.approve(expense) for expense in six_expenses()] == [
        "approved by Elif",
        "approved by Burak",
        "approved by Burak",      # Burak's own conference
        "approved by Cem",
        "approved by Cem",        # Cem's own training course
        "no one may approve it",
    ]


def test_buraks_conference() -> None:
    """5,000 is within the manager's limit of 10,000, and the manager is Burak"""
    conference = Expense("Burak", 5_000, "a conference")

    assert FOUR_LIMITS["Burak"] == 10_000
    assert LimitTable(FOUR_LIMITS).approve(conference) == "approved by Burak"
    assert one_method.approve(conference) == "approved by Cem"
    assert TeamLead().approve(conference) == "approved by Cem"


def test_two_people_approved_their_own() -> None:
    """exactly two of the six expenses are approved by the person who spent the money in
    stage three
    """
    table = LimitTable(FOUR_LIMITS)
    own = [expense for expense in six_expenses()
           if table.approve(expense) == f"approved by {expense.submitter}"]

    assert len(own) == 2


def test_stage_one_output() -> None:
    """stage one's run prints stage one's answer for each of the six expenses"""
    assert by(one_method.stage_one) == [
        "Emre, 800, books", "  stage one:   approved by Elif",
        "Emre, 5000, a laptop", "  stage one:   approved by Burak",
        "Burak, 5000, a conference", "  stage one:   approved by Cem",
        "Emre, 30000, a server", "  stage one:   approved by Cem",
        "Cem, 30000, a training course", "  stage one:   approved by Deniz",
        "Emre, 500000, a new office", "  stage one:   no one may approve it",
    ]


def test_stage_two_output() -> None:
    """stage two's run prints stage two's answer for each of the six expenses"""
    assert by(approver_chain.stage_two) == [
        "Emre, 800, books", "  stage two:   approved by Elif",
        "Emre, 5000, a laptop", "  stage two:   approved by Burak",
        "Burak, 5000, a conference", "  stage two:   approved by Cem",
        "Emre, 30000, a server", "  stage two:   approved by Cem",
        "Cem, 30000, a training course", "  stage two:   approved by Deniz",
        "Emre, 500000, a new office", "  stage two:   no one may approve it",
    ]


def test_stage_three_order_comes_from_the_limits() -> None:
    """in stage three the limits decide the order, not the order of the rows"""
    reversed_rows = dict(reversed(FOUR_LIMITS.items()))
    assert list(reversed_rows) == ["Deniz", "Cem", "Burak", "Elif"]
    table = LimitTable(FOUR_LIMITS)
    reversed_table = LimitTable(reversed_rows)

    assert ([reversed_table.approve(expense) for expense in six_expenses()]
            == [table.approve(expense) for expense in six_expenses()])


def test_stage_three_output() -> None:
    """stage three's run marks the two expenses approved by the person who spent them"""
    assert by(limit_table.stage_three) == [
        "Emre, 800, books", "  stage three: approved by Elif",
        "Emre, 5000, a laptop", "  stage three: approved by Burak",
        "Burak, 5000, a conference", "  stage three: approved by Burak  <- his own expense",
        "Emre, 30000, a server", "  stage three: approved by Cem",
        "Cem, 30000, a training course", "  stage three: approved by Cem  <- his own expense",
        "Emre, 500000, a new office", "  stage three: no one may approve it",
    ]


def test_skipping_table_is_correct() -> None:
    """the table that skips the submitter keeps the rule for all six expenses"""
    table = SkippingLimitTable(FOUR_LIMITS)

    assert [table.approve(expense) for expense in six_expenses()] == THE_RULE_SAYS


def test_skipping_table_moves_on() -> None:
    """Burak's 5,000 goes to Cem and Cem's 30,000 goes to Deniz in the skipping table"""
    table = SkippingLimitTable(FOUR_LIMITS)

    assert table.approve(Expense("Burak", 5_000, "a conference")) == "approved by Cem"
    assert table.approve(Expense("Cem", 30_000, "a training course")) == "approved by Deniz"


def test_skipping_table_holds_the_rule_in_a_loop() -> None:
    """the skipping table applies the submitter rule itself, in a loop over the rows"""
    code = tidy_code_of(SkippingLimitTable)

    assert count_of(code, "for ") == 1
    assert count_of(code, "submitter") == 1
    assert count_of(code, "self._approvers_from(expense.amount)") == 1, (
        "the rows from the first limit that covers the amount, in order of limit")
    for name in NAMES:
        assert count_of(code, name) == 0, name


def test_skipping_table_output() -> None:
    """the skipping table's run prints the rule's answer for each of the six expenses"""
    assert by(skipping_table.skipping_table) == [
        "Emre, 800, books", "  skipping table: approved by Elif",
        "Emre, 5000, a laptop", "  skipping table: approved by Burak",
        "Burak, 5000, a conference", "  skipping table: approved by Cem",
        "Emre, 30000, a server", "  skipping table: approved by Cem",
        "Cem, 30000, a training course", "  skipping table: approved by Deniz",
        "Emre, 500000, a new office", "  skipping table: no one may approve it",
    ]
