"""Stage two: the department copies everyone into a new tuple."""

from typing import Self

from dev.kaldiroglu.iterator.orgchart.domain import Employee


class CopyingDepartment:
    """A department that copies everyone into a new tuple on every call.

    It is better than stage one. The recursion is written once, here. Callers get a copy
    they cannot change, and they no longer see how the department stores people.

    What it costs:

    - Every call copies the whole department, even when the caller needs only the first
      person who matches.
    - The copy has one order: members first, then each sub-department in turn. A caller
      that needs another order must ask for another method.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self._members: list[Employee] = []
        self._units: list[CopyingDepartment] = []

    def add(self, employee: Employee) -> Self:
        self._members.append(employee)
        return self

    def add_unit(self, unit: CopyingDepartment) -> Self:
        self._units.append(unit)
        return self

    def everyone(self) -> tuple[Employee, ...]:
        """Everyone in this department and below it, as a new tuple."""
        collected = list(self._members)
        for unit in self._units:
            collected.extend(unit.everyone())
        return tuple(collected)


def stage_two() -> None:
    """Stage two: the department copies everyone into a new tuple, on every call."""
    sales = CopyingDepartment("Sales").add(Employee("Deniz", "head of sales"))
    print(f"Stage two: every call makes a new copy: {sales.everyone() is not sales.everyone()}")
