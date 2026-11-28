"""The employee that GoF's sample code walks and prints."""

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Employee:
    """GoF's sample code walks a list of employees and prints each one."""

    name: str

    def __str__(self) -> str:
        return self.name


def listed(items: Iterable[object]) -> str:
    """The items in square brackets, separated by commas, each as `str` shows it."""
    return f"[{', '.join(map(str, items))}]"


NAMES = ("Ayse", "Deniz", "Elif")
"""The three employees every list in this example holds."""
