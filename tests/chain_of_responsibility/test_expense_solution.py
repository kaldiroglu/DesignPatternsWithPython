"""The same six expenses through the chain. Every figure the slides of the pattern quote is
checked here.
"""

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.chain_of_responsibility.expense import solution
from dev.kaldiroglu.chain_of_responsibility.expense.common import Expense, six_expenses
from dev.kaldiroglu.chain_of_responsibility.expense.solution import (
    Approver,
    AuditLog,
    ExpenseHandler,
    sample_chain,
)


def test_the_six_answers() -> None:
    """the chain gives the six answers the rule asks for"""
    chain = sample_chain()

    assert [chain.handle(expense) for expense in six_expenses()] == [
        "approved by Elif",
        "approved by Burak",
        "approved by Cem",        # past Burak, who refuses his own
        "approved by Cem",
        "approved by Deniz",      # past Cem, who refuses his own
        "no one may approve it",
    ]


def test_the_audit_log_saw_six() -> None:
    """the audit log saw 6 expenses, including the one nobody could approve"""
    chain = sample_chain()
    for expense in six_expenses():
        chain.handle(expense)

    assert len(chain.seen) == len(six_expenses()) == 6
    assert chain.seen == six_expenses()


def test_the_end_of_the_chain_answers() -> None:
    """an expense of 500,000 passes every approver, and the end of the chain still answers"""
    office = Expense("Emre", 500_000, "a new office")

    assert sample_chain().handle(office) == "no one may approve it"
    assert Approver("Elif", 1_000).handle(Expense("Emre", 2_000, "a desk")) == (
        "no one may approve it")


def test_an_approver_has_both_rules() -> None:
    """an approver checks both its limit and that the expense is not its own"""
    burak = Approver("Burak", 10_000)

    assert burak.handle(Expense("Emre", 10_000, "a laptop")) == "approved by Burak"
    assert burak.handle(Expense("Emre", 10_001, "a laptop")) == "no one may approve it"
    assert burak.handle(Expense("Burak", 5_000, "a conference")) == "no one may approve it"


def test_buraks_eight_hundred() -> None:
    """today the chain gives Burak's 800 to Elif: within her limit, and not her own"""
    assert sample_chain().handle(Expense("Burak", 800, "a book")) == "approved by Elif"


def test_a_finance_check_is_one_more_link() -> None:
    """a finance check between Burak and Cem is one more link, and no approver changes"""
    checked: list[Expense] = []

    class FinanceCheck(ExpenseHandler):
        def _try_to_handle(self, expense: Expense) -> str | None:
            if expense.amount > 20_000:
                checked.append(expense)
            return None

    audit = AuditLog()
    (audit.then(Approver("Elif", 1_000))
          .then(Approver("Burak", 10_000))
          .then(FinanceCheck())
          .then(Approver("Cem", 50_000))
          .then(Approver("Deniz", 200_000)))

    assert [audit.handle(expense) for expense in six_expenses()] == [
        "approved by Elif", "approved by Burak", "approved by Cem",
        "approved by Cem", "approved by Deniz", "no one may approve it"]
    assert [expense.purpose for expense in checked] == [
        "a server", "a training course", "a new office"], (
        "the 30,000 server, the 30,000 course and the 500,000 office")


def test_no_link_names_another() -> None:
    """the submitter knows only the first link: no handler class names an approver, and an
    approver creates no handler
    """
    approver = tidy_code_of(Approver)
    handler = tidy_code_of(ExpenseHandler)
    for name in ("Elif", "Burak", "Cem", "Deniz"):
        assert count_of(approver, name) == 0, name
        assert count_of(handler, name) == 0, name
    rule = tidy_code_of(Approver._try_to_handle)
    for handler_class in ("Approver", "AuditLog", "ExpenseHandler"):
        assert count_of(rule, handler_class) == 0, handler_class


def test_six_expenses_output() -> None:
    """the six-expenses run prints each design's answer for the six expenses"""
    assert by(solution.six_expenses_everywhere) == [
        "Emre, 800, books",
        "  stage one:   approved by Elif",
        "  stage two:   approved by Elif",
        "  stage three: approved by Elif",
        "  chain:       approved by Elif",
        "Emre, 5000, a laptop",
        "  stage one:   approved by Burak",
        "  stage two:   approved by Burak",
        "  stage three: approved by Burak",
        "  chain:       approved by Burak",
        "Burak, 5000, a conference",
        "  stage one:   approved by Cem",
        "  stage two:   approved by Cem",
        "  stage three: approved by Burak",
        "  chain:       approved by Cem",
        "Emre, 30000, a server",
        "  stage one:   approved by Cem",
        "  stage two:   approved by Cem",
        "  stage three: approved by Cem",
        "  chain:       approved by Cem",
        "Cem, 30000, a training course",
        "  stage one:   approved by Deniz",
        "  stage two:   approved by Deniz",
        "  stage three: approved by Cem",
        "  chain:       approved by Deniz",
        "Emre, 500000, a new office",
        "  stage one:   no one may approve it",
        "  stage two:   no one may approve it",
        "  stage three: no one may approve it",
        "  chain:       no one may approve it",
    ]


def test_audit_log_output() -> None:
    """the audit-log run prints each expense and its answer, then that the audit log saw
    all 6
    """
    assert by(solution.audit_log) == [
        "Expense info: by Emre amount: 800 --> approved by Elif",
        "Expense info: by Emre amount: 5000 --> approved by Burak",
        "Expense info: by Burak amount: 5000 --> approved by Cem",
        "Expense info: by Emre amount: 30000 --> approved by Cem",
        "Expense info: by Cem amount: 30000 --> approved by Deniz",
        "Expense info: by Emre amount: 500000 --> no one may approve it",
        "The audit log saw 6 expenses.",
    ]
