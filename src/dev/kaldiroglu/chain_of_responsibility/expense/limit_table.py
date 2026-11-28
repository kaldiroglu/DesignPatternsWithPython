"""Stage three: a table of limits, set up when the program starts.

No names in the code, no order fixed in a class: add a row and there is a new level. The
table finds the approver with the smallest limit that covers the amount. But the table only
knows amounts. When the manager spends 5,000, the table sends it to the manager, who
approves an expense of their own. The rule "not your own expense" belongs to the approver,
and the table has no place for it.
"""

from bisect import bisect_left
from collections.abc import Mapping
from operator import itemgetter

from dev.kaldiroglu.chain_of_responsibility.expense.common import Expense, six_expenses

FOUR_LIMITS = {"Elif": 1_000, "Burak": 10_000, "Cem": 50_000, "Deniz": 200_000}
"""The rows the runs put in the table: each approver and the largest amount they approve."""


class LimitTable:
    """A table from each approver to their limit. It chooses by amount alone."""

    def __init__(self, limits: Mapping[str, int]) -> None:
        self._rows = sorted((limit, approver) for approver, limit in limits.items())

    def _approvers_from(self, amount: int) -> list[str]:
        """The approvers whose limit covers the amount, smallest limit first."""
        first = bisect_left(self._rows, amount, key=itemgetter(0))
        return [approver for _, approver in self._rows[first:]]

    def approve(self, expense: Expense) -> str:
        approvers = self._approvers_from(expense.amount)
        if not approvers:
            return "no one may approve it"
        return f"approved by {approvers[0]}"


def stage_three() -> None:
    """Stage three: a table of limits chooses by amount alone.

    So Burak approves his own 5,000, and Cem his own 30,000.
    """
    table = LimitTable(FOUR_LIMITS)
    for expense in six_expenses():
        answer = table.approve(expense)
        own = answer == f"approved by {expense.submitter}"
        print(expense)
        print(f"  stage three: {answer}{'  <- his own expense' if own else ''}")
