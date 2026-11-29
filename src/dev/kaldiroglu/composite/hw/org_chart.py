"""Homework 1: an org chart, its headcount and its salary cost, and the sharing trap.

| GoF role  | Class                    |
|-----------|--------------------------|
| Component | `Employee`, a protocol   |
| Leaf      | `IndividualContributor`  |
| Composite | `Manager`                |

The roll-up is the easy half. The other half: when one person reports to two managers, the
structure is no longer a tree but a graph, and every roll-up counts that person twice. No
error is raised. A cycle is refused when it is added, because a cycle does not give a wrong
answer: it never ends.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Protocol, Self, runtime_checkable


@runtime_checkable
class Employee(Protocol):
    """The Component: anyone on the chart, with reports or without. Both roll-ups answer for
    this person and everyone below."""

    @property
    def name(self) -> str: ...

    @property
    def total_cost(self) -> int:
        """The salaries of this person and everyone below, in whole liras."""
        ...

    @property
    def headcount(self) -> int:
        """This person and everyone below."""
        ...

    def render(self, indent: str = "") -> str: ...


@dataclass(frozen=True, eq=False)
class IndividualContributor:
    """A Leaf: someone with no reports."""

    name: str
    role: str
    salary: int

    @property
    def total_cost(self) -> int:
        return self.salary

    @property
    def headcount(self) -> int:
        return 1

    def render(self, indent: str = "") -> str:
        return f"{indent}{self.name} — {self.role} ({self.salary})"


class Manager:
    """The Composite: someone with reports, who is also somebody's report.

    A manager counts their own salary as well as their reports'. That is a decision: if a
    manager did not count themselves, the cost of the company would leave out its chief.
    """

    def __init__(self, name: str, role: str, salary: int) -> None:
        self.name = name
        self.role = role
        self.salary = salary
        self._reports: list[Employee] = []

    def add(self, report: Employee) -> Self:
        if report is self:
            raise ValueError("nobody reports to themselves")
        if _reaches(report, self):
            raise ValueError(f"that would make a cycle: {report.name} already manages {self.name}")
        self._reports.append(report)
        return self

    @property
    def reports(self) -> tuple[Employee, ...]:
        return tuple(self._reports)

    def __iter__(self) -> Iterator[Employee]:
        return iter(self.reports)

    def __len__(self) -> int:
        return len(self._reports)

    @property
    def total_cost(self) -> int:
        return self.salary + sum(report.total_cost for report in self._reports)

    @property
    def headcount(self) -> int:
        return 1 + sum(report.headcount for report in self._reports)

    def render(self, indent: str = "") -> str:
        return "\n".join([f"{indent}{self.name} — {self.role} ({self.salary})",
                          *(report.render(indent + "    ") for report in self._reports)])

    @property
    def distinct_headcount(self) -> int:
        """How many different people are in this part of the chart, this manager included.

        `headcount` adds up the tree, so a person reached by two routes is counted twice.
        Counting each object once gives the true number, and the gap between the two is the
        point of the exercise.
        """
        return len({id(person): person for person in _everyone(self)})


def _everyone(employee: Employee) -> Iterator[Employee]:
    """This employee and everyone below, once for each route that reaches them."""
    yield employee
    if isinstance(employee, Manager):
        for report in employee.reports:
            yield from _everyone(report)


def _reaches(start: Employee, target: Employee) -> bool:
    return any(person is target for person in _everyone(start))


def two_managers() -> None:
    """The roll-ups, then Cem reports to two managers and is counted twice."""
    ayse = IndividualContributor("Ayse", "engineer", 90_000)
    bora = IndividualContributor("Bora", "engineer", 85_000)
    cem = IndividualContributor("Cem", "designer", 80_000)

    engineering = Manager("Deniz", "eng manager", 120_000).add(ayse).add(bora)
    design = Manager("Ece", "design manager", 115_000).add(cem)
    chief = Manager("Fatma", "CTO", 180_000).add(engineering).add(design)

    print(chief.render())
    print()
    print(f"headcount  {chief.headcount}")
    print(f"total cost {chief.total_cost}")
    print(f"engineering only: {engineering.headcount} people, {engineering.total_cost}")

    print()
    print("Now the part a tree cannot express. Cem is a designer who also")
    print("works permanently inside the engineering team, so he reports to")
    print("both Ece and Deniz.")

    engineering.add(cem)  # the same object, in two places

    print()
    print(f"headcount now          {chief.headcount}  <- Cem counted twice")
    print(f"distinct headcount     {chief.distinct_headcount}  <- the true number")
    print(f"total cost now         {chief.total_cost}  <- and his salary paid twice")

    print()
    print("Nothing threw. Nothing warned. The structure is now a graph and")
    print("every roll-up over it silently over-counts.")
    print()
    print("A cycle is caught, because that one hangs the program:")
    try:
        engineering.add(chief)
    except ValueError as error:
        print(f"  rejected: {error}")
