"""A health check in a company, written as a visitor.

`HealthVisitor` checks everyone who has worked more than five years, every manager's
psychological state, and the boss if the boss is over fifty. Two things to see:

- `Boss` is not an `Employee`. A visitor can visit classes that have no common parent.
- There is one `visit_employee` for `Employee` and its four subclasses, so
  `HealthVisitor` tests `isinstance(employee, Manager)` inside it.

`hire` picks employees with `random.randrange`, so a run prints something different each
time.
"""

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

BASE_SALARY = 500
"""What one year of work adds to a salary."""
MANAGEMENT_PAYMENT = 3000
"""What a manager is paid on top, and a director once more."""


@dataclass
class Employee:
    """A ConcreteElement: an employee. Every attribute can be set from outside."""

    no: int
    name: str
    year: int
    department: str

    def work(self) -> None:
        print("Employee is working!")

    @property
    def salary(self) -> int:
        return self.year * BASE_SALARY

    def print_info(self) -> None:
        print(f"\nNo: {self.no}")
        print(f"Name:{self.name}")
        print(f"Year: {self.year}")
        print(f"Department: {self.department}")

    def accept(self, visitor: Visitor) -> None:
        visitor.visit_employee(self)


class Engineer(Employee):
    """An employee who works on a project."""

    def __init__(self, no: int, name: str, year: int, department: str, project: str) -> None:
        super().__init__(no, name, year, department)
        self._project = project

    def work(self) -> None:
        print(f"Engineer is working on a project: {self._project}")

    def assign_task(self, task: str) -> None:
        print(f"Engineer {self.name} works on the task: {task}")


class Manager(Employee):
    """An employee who manages a department.

    `department` is where the manager works. The department managed is kept for the
    class's own use, and nothing outside it can read it.
    """

    def __init__(self, no: int, name: str, year: int, working_department: str,
                 department_managed: str) -> None:
        super().__init__(no, name, year, working_department)
        self._department_managed = department_managed

    def work(self) -> None:
        print("Manager is working!")
        self.manage()

    def manage(self) -> None:
        print(f"Manager manages department: {self._department_managed}")

    @property
    def salary(self) -> int:
        return super().salary + MANAGEMENT_PAYMENT

    def print_info(self) -> None:
        print("\nManager Info")
        super().print_info()
        print(f"Managing Department: {self._department_managed}")


class Director(Manager):
    """A manager who manages the whole company and is paid a bonus."""

    def __init__(self, no: int, name: str, year: int, working_department: str,
                 department_managed: str, bonus: int) -> None:
        super().__init__(no, name, year, working_department, department_managed)
        self._bonus = bonus

    def work(self) -> None:
        print("Director is working!")
        self.manage()

    def manage(self) -> None:
        print("Director manages whole company!")
        self.make_a_strategic_plan()

    def make_a_strategic_plan(self) -> None:
        print("Director makes a strategic plan for the company!")

    @property
    def salary(self) -> int:
        return super().salary + MANAGEMENT_PAYMENT + self._bonus

    def print_info(self) -> None:
        print("\nDirector Info")
        super().print_info()


class Secretary(Employee):
    """An employee who serves a manager."""

    def __init__(self, no: int, name: str, year: int, department: str,
                 manager_served: Manager) -> None:
        super().__init__(no, name, year, department)
        self._manager_served = manager_served

    def serve(self) -> None:
        print(f"Secretary {self.name} serves her manager: {self._manager_served.name}")


@dataclass(frozen=True)
class Boss:
    """A ConcreteElement that is not an Employee: the owner of the company."""

    name: str
    age: int

    def accept(self, visitor: Visitor) -> None:
        visitor.visit_boss(self)


class Visitor(ABC):
    """The Visitor: one method for `Employee` and its subclasses, and one for `Boss`."""

    @abstractmethod
    def visit_employee(self, employee: Employee) -> None: ...

    @abstractmethod
    def visit_boss(self, boss: Boss) -> None: ...


class HealthVisitor(Visitor):
    """The ConcreteVisitor: the health check."""

    def visit_employee(self, employee: Employee) -> None:
        if isinstance(employee, Manager):
            self._check_psychological_status(employee)
        if employee.year > 5:
            self._check_health_status(employee)

    def visit_boss(self, boss: Boss) -> None:
        if boss.age > 50:
            print(f"Checking the health status of boss: {boss.name}")

    def _check_health_status(self, employee: Employee) -> None:
        print(f"Checking the health status of employee: {employee.no} {employee.name}")

    def _check_psychological_status(self, manager: Manager) -> None:
        print(f"Checking the psychological status of manager: {manager.no} {manager.name}")


def hire() -> Employee:
    """HR: one of ten employees, chosen at random."""
    match i := random.randrange(10):
        case 0:
            return Employee(i + 1, "Ali", 4, "Production")
        case 1:
            return Secretary(i + 1, "Sevim", 9, "Sales",
                             Manager(12, "Kamil", 17, "Sales", "Sales"))
        case 2:
            return Engineer(i + 1, "Burhan", 5, "Production", "Improving production.")
        case 3:
            return Manager(i + 1, "Metin", 14, "Production", "Production")
        case 4:
            return Director(i + 1, "Salih", 24, "Management", "Management", 4500)
        case 5:
            return Employee(i + 1, "Firdevs", 4, "Production")
        case 6:
            return Secretary(i + 1, "Ayse", 9, "Sales",
                             Manager(12, "Kamil", 17, "Sales", "Sales"))
        case 7:
            return Engineer(i + 1, "Mahmut", 5, "Production", "Improving production.")
        case 8:
            return Manager(i + 1, "İsmail", 14, "Production", "Production")
        case _:
            return Director(i + 1, "Zeynep", 14, "Management", "Management", 4500)


@dataclass
class Company:
    """The ObjectStructure: sends the visitor to every employee."""

    size: int
    employees: list[Employee] = field(default_factory=list)

    def populate(self) -> None:
        """Hires `size` employees at random."""
        self.employees.extend(hire() for _ in range(self.size))

    def accept(self, visitor: Visitor) -> None:
        for employee in self.employees:
            employee.accept(visitor)


def health_check() -> None:
    """Five random employees and the boss get a health check."""
    company = Company(5)
    company.populate()
    visitor = HealthVisitor()
    company.accept(visitor)
    Boss("Memet Emmi", 52).accept(visitor)
