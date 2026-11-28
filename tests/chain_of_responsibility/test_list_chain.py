"""The chain kept as a list: the same answers as the chain with a link to the next handler,
and no handler knows another.
"""

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.chain_of_responsibility.expense import list_chain, solution
from dev.kaldiroglu.chain_of_responsibility.expense.common import six_expenses
from dev.kaldiroglu.chain_of_responsibility.expense.list_chain import (
    ApprovalChain,
    Approver,
    AuditLog,
    Link,
)


def _chain(audit: AuditLog) -> ApprovalChain:
    """The audit log first, then the four approvers."""
    return ApprovalChain(audit,
                         Approver("Elif", 1_000),
                         Approver("Burak", 10_000),
                         Approver("Cem", 50_000),
                         Approver("Deniz", 200_000))


def test_same_answers_as_the_linked_chain() -> None:
    """the list gives the same six answers as the chain with a link to the next handler"""
    in_a_list = _chain(AuditLog())
    linked = solution.sample_chain()

    assert ([in_a_list.handle(expense) for expense in six_expenses()]
            == [linked.handle(expense) for expense in six_expenses()])
    assert in_a_list.handle(six_expenses()[2]) == "approved by Cem"


def test_no_handler_knows_another() -> None:
    """no handler has an attribute that holds another handler"""
    audit = AuditLog()
    _chain(audit).handle(six_expenses()[0])
    for handler in (Approver("Elif", 1_000), audit):
        assert isinstance(handler, Link)
        held = [value for value in vars(handler).values()
                if isinstance(value, Link)
                or (isinstance(value, list) and any(isinstance(v, Link) for v in value))]
        assert held == [], type(handler).__name__


def test_the_loop_does_the_passing() -> None:
    """the passing is one loop in ApprovalChain"""
    code = tidy_code_of(ApprovalChain)

    assert count_of(code, "for link in self._links:") == 1
    assert count_of(code, "link.try_to_handle(expense)") == 1


def test_the_list_order_is_the_chain_order() -> None:
    """the order of the list is the order of the chain: with Cem first, Cem approves Emre's
    800
    """
    cem_first = ApprovalChain(Approver("Cem", 50_000), Approver("Elif", 1_000))

    assert cem_first.handle(six_expenses()[0]) == "approved by Cem"


def test_the_audit_log_saw_six() -> None:
    """the audit log sees all six expenses"""
    audit = AuditLog()
    chain = _chain(audit)
    for expense in six_expenses():
        chain.handle(expense)

    assert audit.seen == six_expenses()


def test_list_chain_output() -> None:
    """the list-chain run prints the six answers"""
    assert by(list_chain.list_chain) == [
        "Emre, 800, books: approved by Elif",
        "Emre, 5000, a laptop: approved by Burak",
        "Burak, 5000, a conference: approved by Cem",
        "Emre, 30000, a server: approved by Cem",
        "Cem, 30000, a training course: approved by Deniz",
        "Emre, 500000, a new office: no one may approve it",
    ]
