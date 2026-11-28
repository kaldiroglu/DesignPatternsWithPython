"""The employee that every stage of the org chart walks."""

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Employee:
    """A person in the company. A value: two employees with the same name and role are equal."""

    name: str
    role: str

    def __str__(self) -> str:
        return f"{self.name} ({self.role})"


def listed(items: Iterable[object]) -> str:
    """The items in square brackets, separated by commas, each as `str` shows it."""
    return f"[{', '.join(map(str, items))}]"
