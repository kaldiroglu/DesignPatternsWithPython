"""Homework 2: what an overdue item costs, under one of three fee rules."""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class Loan:
    """One overdue item.

    - `title`: what was borrowed
    - `days_late`: how many days past the due date
    - `daily_rate`: the base charge per day, in minor units
    """

    title: str
    days_late: int
    daily_rate: int

    def __post_init__(self) -> None:
        if self.days_late < 0:
            raise ValueError("an item cannot be returned before it is due")


@runtime_checkable
class FeeRule(Protocol):
    """The Strategy: what a class of member is charged for keeping something too long.

    These are rules a library really uses. The exercise adds a fourth, and then asks whether
    it belongs here at all.
    """

    @property
    def name(self) -> str:
        """The rule's name, for the receipt."""
        ...

    def charge(self, loan: Loan) -> int:
        """The charge in minor units. Never negative."""
        ...


class StandardFee:
    """A ConcreteStrategy: the daily rate, every day, with no upper limit."""

    name = "STANDARD"

    def charge(self, loan: Loan) -> int:
        return loan.days_late * loan.daily_rate


@dataclass(frozen=True)
class CappedFee:
    """A ConcreteStrategy: the daily rate, but never more than the item costs to replace."""

    cap: int
    name = "CAPPED"

    def charge(self, loan: Loan) -> int:
        return min(self.cap, loan.days_late * loan.daily_rate)


@dataclass(frozen=True)
class GraceThenDouble:
    """A ConcreteStrategy: nothing for the first few days, then twice the rate.

    This rule is not a multiplier, and that is why a fee rule is a method, not a number. A
    design that made the fee rule an `int` rate per day could not express it.
    """

    grace_days: int
    name = "GRACE_THEN_DOUBLE"

    def charge(self, loan: Loan) -> int:
        chargeable = max(0, loan.days_late - self.grace_days)
        return chargeable * loan.daily_rate * 2


@dataclass
class ReturnsDesk:
    """The Context: charges a returned loan under whichever rule the member's class has."""

    rule: FeeRule

    def charge(self, loan: Loan) -> int:
        return self.rule.charge(loan)


def charge_a_late_book() -> None:
    """Charges the same late book under three fee rules, changed on one returns desk."""
    ten_days_late = Loan("Design Patterns", 10, 50)
    desk = ReturnsDesk(StandardFee())

    rules: list[FeeRule] = [StandardFee(), CappedFee(300), GraceThenDouble(3)]
    print(f"'{ten_days_late.title}', {ten_days_late.days_late} days late, "
          f"{ten_days_late.daily_rate} a day:")
    for rule in rules:
        desk.rule = rule
        print(f"  {desk.rule.name}: {desk.charge(ten_days_late)}")

    two_days_late = Loan("Design Patterns", 2, 50)
    print(f"Two days late: STANDARD {StandardFee().charge(two_days_late)}, "
          f"GRACE_THEN_DOUBLE {GraceThenDouble(3).charge(two_days_late)}")
