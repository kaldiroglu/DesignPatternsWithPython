"""Stage one: the department gives out its own lists.

It is called open because its internal lists are open to every caller.
"""

from typing import Self

from dev.kaldiroglu.iterator.orgchart.domain import Employee, listed


class OpenDepartment:
    """A department that returns its two internal lists, and each caller walks them.

    A department has members and sub-departments. Payroll, the phone book and every other
    program need everyone in the department. It works. What it costs:

    - Every caller writes the same recursion. See `payslips`.
    - Callers get the real lists, so a caller can add or remove people by mistake.
    - The department can never change how it stores people. Every caller depends on
      `list`.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self._members: list[Employee] = []
        self._units: list[OpenDepartment] = []

    def add(self, employee: Employee) -> Self:
        self._members.append(employee)
        return self

    def add_unit(self, unit: OpenDepartment) -> Self:
        self._units.append(unit)
        return self

    @property
    def members(self) -> list[Employee]:
        """The internal list itself."""
        return self._members

    @property
    def units(self) -> list[OpenDepartment]:
        """The internal list itself."""
        return self._units


def payslips(department: OpenDepartment) -> list[str]:
    """One caller of `OpenDepartment`: payroll writes the recursion itself.

    The phone book, the roll call and every other caller write the same recursion again.
    """
    slips = [f"payslip for {employee.name}" for employee in department.members]
    for unit in department.units:
        slips.extend(payslips(unit))
    return slips


def stage_one() -> None:
    """Stage one: the department gives out its internal lists, so a caller can change them."""
    ali = Employee("Ali", "sales")
    sales = OpenDepartment("Sales").add(Employee("Deniz", "head of sales")).add(ali)
    sales.members.remove(ali)
    print(f"Stage one: a caller removed Ali from the real list. Payroll: {listed(payslips(sales))}")
