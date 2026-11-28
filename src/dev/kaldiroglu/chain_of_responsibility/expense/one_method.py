"""Stage one: one function decides who approves.

It is correct: nobody approves above their limit, and nobody approves their own expense.
But every approver's name and limit is written here, and every rule is one more condition
in this function. A new level, or a person on leave, is an edit to this function.
"""

from dev.kaldiroglu.chain_of_responsibility.expense.common import Expense, six_expenses


def approve(expense: Expense) -> str:
    """Who approves the expense: one `if` per level, each with the own-expense rule."""
    amount, submitter = expense.amount, expense.submitter
    if amount <= 1_000 and submitter != "Elif":
        return "approved by Elif"
    if amount <= 10_000 and submitter != "Burak":
        return "approved by Burak"
    if amount <= 50_000 and submitter != "Cem":
        return "approved by Cem"
    if amount <= 200_000 and submitter != "Deniz":
        return "approved by Deniz"
    return "no one may approve it"


def stage_one() -> None:
    """Stage one: one function decides who approves each of the six expenses."""
    for expense in six_expenses():
        print(expense)
        print(f"  stage one:   {approve(expense)}")
