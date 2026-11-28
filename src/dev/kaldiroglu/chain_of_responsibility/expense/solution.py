"""The pattern: a chain of handlers, each with a link to the next one.

`ExpenseHandler` is the Handler. It holds the link to the next handler, and its `handle`
asks this handler first and passes the expense on if this handler does not answer. If there
is no next handler, nobody handled the expense. This is GoF consequence 3 (receipt isn't
guaranteed), and the chain says so instead of failing.

`Approver` and `AuditLog` are the ConcreteHandlers. Each one writes only
`_try_to_handle`, its own rule, and returns its answer or `None` to pass the expense on. The
client knows only the first handler.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import final

from dev.kaldiroglu.chain_of_responsibility.expense import approver_chain, one_method
from dev.kaldiroglu.chain_of_responsibility.expense.common import Expense, six_expenses
from dev.kaldiroglu.chain_of_responsibility.expense.limit_table import FOUR_LIMITS, LimitTable


@dataclass(eq=False)
class ExpenseHandler(ABC):
    """The Handler: one link in the chain. It knows only the next link, by this type.

    The link is there only for the chain. A new handler starts with no next link, so it is
    the end of the chain until `then` links one.
    """

    _next: ExpenseHandler | None = field(default=None, init=False, repr=False)

    def then[H: ExpenseHandler](self, handler: H) -> H:
        """Links the next handler and returns it, so a chain can be written in one line."""
        self._next = handler
        return handler

    @final
    def handle(self, expense: Expense) -> str:
        """The answer of the first handler in the chain that answers, from this one on."""
        answer = self._try_to_handle(expense)
        if answer is not None:
            return answer
        if self._next is None:
            return "no one may approve it"
        return self._next.handle(expense)

    @abstractmethod
    def _try_to_handle(self, expense: Expense) -> str | None:
        """Returns the answer, or `None` to pass the expense on."""


@dataclass(eq=False)
class Approver(ExpenseHandler):
    """A ConcreteHandler: a person with a limit.

    The approver decides by its own rule: the amount is within the limit, and the expense
    is not its own. Both conditions are here, in the link, so the chain needs no table and
    the client needs no names.
    """

    name: str
    limit: int

    def _try_to_handle(self, expense: Expense) -> str | None:
        if expense.amount <= self.limit and expense.submitter != self.name:
            return f"approved by {self.name}"
        return None


@dataclass(eq=False)
class AuditLog(ExpenseHandler):
    """A ConcreteHandler that never decides: it records every expense and passes it on.

    It is put at the front of the chain without changing any approver. A link may do some
    work and still pass the request on.
    """

    _seen: list[Expense] = field(default_factory=list, init=False)

    @property
    def seen(self) -> list[Expense]:
        """A copy of the expenses this link has recorded, in the order they came."""
        return list(self._seen)

    def _try_to_handle(self, expense: Expense) -> str | None:
        self._seen.append(expense)
        return None


def sample_chain() -> AuditLog:
    """The chain of the runs: the audit log first, then the four approvers."""
    audit = AuditLog()
    (audit.then(Approver("Elif", 1_000))
          .then(Approver("Burak", 10_000))
          .then(Approver("Cem", 50_000))
          .then(Approver("Deniz", 200_000)))
    return audit


def six_expenses_everywhere() -> None:
    """Runs the same six expenses through the three stages and through the chain.

    The promise: every expense is approved by someone with enough authority, and never by
    the person who spent it.
    """
    lead = approver_chain.TeamLead()
    table = LimitTable(FOUR_LIMITS)
    chain = sample_chain()
    for expense in six_expenses():
        print(expense)
        print(f"  stage one:   {one_method.approve(expense)}")
        print(f"  stage two:   {lead.approve(expense)}")
        print(f"  stage three: {table.approve(expense)}")
        print(f"  chain:       {chain.handle(expense)}")


def audit_log() -> None:
    """The chain with the audit log at the front: each answer, then how many it saw.

    The audit log sees every expense, including the one nobody may approve.
    """
    audit = sample_chain()
    for expense in six_expenses():
        print(f"Expense info: by {expense.submitter} amount: {expense.amount}"
              f" --> {audit.handle(expense)}")
    print(f"The audit log saw {len(audit.seen)} expenses.")
