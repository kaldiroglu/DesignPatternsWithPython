"""Stage two: each approver decides, and creates the next one by class.

The rules are now with the people they belong to. But `TeamLead` creates a `Manager`, the
manager creates a `Director`, and so on: the order is fixed in the code. A finance check
between the manager and the director is an edit to `Manager`.
"""

from dev.kaldiroglu.chain_of_responsibility.expense.common import Expense, six_expenses


class TeamLead:
    """The team lead, who knows the manager by class."""

    def approve(self, expense: Expense) -> str:
        if expense.amount <= 1_000 and expense.submitter != "Elif":
            return "approved by Elif"
        return Manager().approve(expense)


class Manager:
    """The manager, who knows the director by class."""

    def approve(self, expense: Expense) -> str:
        if expense.amount <= 10_000 and expense.submitter != "Burak":
            return "approved by Burak"
        return Director().approve(expense)


class Director:
    """The director, who knows the CFO by class."""

    def approve(self, expense: Expense) -> str:
        if expense.amount <= 50_000 and expense.submitter != "Cem":
            return "approved by Cem"
        return Cfo().approve(expense)


class Cfo:
    """The CFO, the last in the line."""

    def approve(self, expense: Expense) -> str:
        if expense.amount <= 200_000 and expense.submitter != "Deniz":
            return "approved by Deniz"
        return "no one may approve it"


def stage_two() -> None:
    """Stage two: each approver decides, and creates the next one by class."""
    lead = TeamLead()
    for expense in six_expenses():
        print(expense)
        print(f"  stage two:   {lead.approve(expense)}")
