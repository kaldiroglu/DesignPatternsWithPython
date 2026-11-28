"""The same chain, kept as a list. The order of the list is the order of the chain, and one
loop in `ApprovalChain.handle` asks each handler in turn. No handler knows another one.

Each handler still decides by its own rule. That is the difference from
`skipping_table.SkippingLimitTable`, whose loop walks names and makes every decision itself.

The module is named `list_chain`, not `list`, so that its name does not read as the
built-in `list`.
"""

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.chain_of_responsibility.expense.common import Expense, six_expenses


@runtime_checkable
class Link(Protocol):
    """The Handler: one handler in a chain kept as a list.

    It decides by its own rule and returns the answer, or `None` to let the next handler
    try. It has no link to the next handler: the list holds the order, and `ApprovalChain`
    does the passing.
    """

    def try_to_handle(self, expense: Expense) -> str | None: ...


@dataclass(frozen=True)
class Approver:
    """A ConcreteHandler: approves if the amount is within its limit and the expense is not
    its own.
    """

    name: str
    limit: int

    def try_to_handle(self, expense: Expense) -> str | None:
        if expense.amount <= self.limit and expense.submitter != self.name:
            return f"approved by {self.name}"
        return None


@dataclass(eq=False)
class AuditLog:
    """A ConcreteHandler: records every expense and never answers, so the next handler
    always gets it.
    """

    _seen: list[Expense] = field(default_factory=list, init=False)

    @property
    def seen(self) -> list[Expense]:
        """A copy of the expenses this handler has recorded, in the order they came."""
        return list(self._seen)

    def try_to_handle(self, expense: Expense) -> str | None:
        self._seen.append(expense)
        return None


class ApprovalChain:
    """The chain: the handlers in a list, in the order they are asked."""

    def __init__(self, *links: Link) -> None:
        self._links = links

    def handle(self, expense: Expense) -> str:
        """The answer of the first handler in the list that answers."""
        for link in self._links:
            answer = link.try_to_handle(expense)
            if answer is not None:
                return answer
        return "no one may approve it"


def list_chain() -> None:
    """The six expenses through the chain kept as a list: the same answers as the chain.

    The audit log is first in the list, then the four approvers.
    """
    chain = ApprovalChain(AuditLog(),
                          Approver("Elif", 1_000),
                          Approver("Burak", 10_000),
                          Approver("Cem", 50_000),
                          Approver("Deniz", 200_000))
    for expense in six_expenses():
        print(f"{expense}: {chain.handle(expense)}")
