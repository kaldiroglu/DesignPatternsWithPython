"""Stage three, repaired in the table: when the approver the table finds is the submitter,
the table moves on to the next higher limit.

The answers are now right. But one method still decides for every approver: an approver
here is only a name, so a rule for one approver puts that name in `approve`. The loop walks
the rows in order of limit, as a chain walks its links, but no approver decides anything.
"""

from dev.kaldiroglu.chain_of_responsibility.expense.common import Expense, six_expenses
from dev.kaldiroglu.chain_of_responsibility.expense.limit_table import FOUR_LIMITS, LimitTable


class SkippingLimitTable(LimitTable):
    """The table of stage three, with a loop that skips the submitter."""

    def approve(self, expense: Expense) -> str:
        for approver in self._approvers_from(expense.amount):
            if approver != expense.submitter:
                return f"approved by {approver}"
        return "no one may approve it"


def skipping_table() -> None:
    """Stage three repaired in the table: the loop skips the submitter.

    Burak's 5,000 goes to Cem, and Cem's 30,000 goes to Deniz, as the rule says.
    """
    table = SkippingLimitTable(FOUR_LIMITS)
    for expense in six_expenses():
        print(expense)
        print(f"  skipping table: {table.approve(expense)}")
