"""Homework 2: the first day of a new person.

Create the accounts, hand over equipment, assign a mentor, send the welcome message.
Employees and contractors differ in two places. The accounts are a primitive operation:
each kind of person must say which ones. The equipment is a hook: by default a laptop is
given, and a contractor, who brings their own, overrides it to give nothing.

The homework question was whether "skip the equipment" should be a flag or a hook. A flag
puts the contractor's rule in `Onboarding`; a hook keeps it in `ContractorOnboarding`.
"""

from abc import ABC, abstractmethod
from typing import final


class Onboarding(ABC):
    """The AbstractClass: `start` is the template method, marked `@final` for type checkers."""

    @final
    def start(self, person: str) -> list[str]:
        """The template method: the steps of the first day, in order."""
        return [
            *self._accounts(person),
            *self._hand_over_equipment(person),
            f"mentor for {person}",
            f"welcome message to {person}",
        ]

    @abstractmethod
    def _accounts(self, person: str) -> list[str]:
        """A primitive operation: which accounts this kind of person gets."""

    def _hand_over_equipment(self, person: str) -> list[str]:
        """A hook: give a laptop."""
        return [f"laptop for {person}"]


class EmployeeOnboarding(Onboarding):
    """An employee gets e-mail and payroll accounts, and the default equipment."""

    def _accounts(self, person: str) -> list[str]:
        return [f"e-mail for {person}", f"payroll for {person}"]


class ContractorOnboarding(Onboarding):
    """A contractor gets e-mail only, and brings their own laptop."""

    def _accounts(self, person: str) -> list[str]:
        return [f"e-mail for {person}"]

    def _hand_over_equipment(self, person: str) -> list[str]:
        return []


def _listed(items: list[str]) -> str:
    return f"[{', '.join(items)}]"


def two_first_days() -> None:
    """The first day of an employee and of a contractor, who gets no laptop."""
    print(f"Employee Elif:   {_listed(EmployeeOnboarding().start('Elif'))}")
    print(f"Contractor Mert: {_listed(ContractorOnboarding().start('Mert'))}")
