"""What every stage shares: the expense, and the six expenses that every stage runs on.

Elif leads the team (up to 1,000), Burak manages (10,000), Cem directs (50,000) and Deniz
is the CFO (200,000). Emre is an engineer.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Expense:
    """An expense claim: who spent the money, how much, and what for."""

    submitter: str
    amount: int
    purpose: str

    def __str__(self) -> str:
        return f"{self.submitter}, {self.amount}, {self.purpose}"


def six_expenses() -> list[Expense]:
    """The six expenses that every stage runs on, in the order the runs print them."""
    return [
        Expense("Emre", 800, "books"),
        Expense("Emre", 5_000, "a laptop"),
        Expense("Burak", 5_000, "a conference"),
        Expense("Emre", 30_000, "a server"),
        Expense("Cem", 30_000, "a training course"),
        Expense("Emre", 500_000, "a new office"),
    ]
