"""Stage three: the department walks itself and calls the caller back for each person.

The change report at the end of this module is where the design fails: HR must compare two
charts side by side, and a callback walks one chart at a time.
"""

from collections import deque
from collections.abc import Callable
from typing import Self

from dev.kaldiroglu.iterator.orgchart.domain import Employee, listed


class CallbackDepartment:
    """A department that runs the walk and calls a function for each person.

    The best of the three. Nothing is copied. The department hides how it stores people. And
    it offers two orders: department by department (`for_each_member`), and level by level
    (`for_each_member_by_level`), which the phone book wants.

    What it cannot do: the department decides when the walk starts, how fast it goes and
    when it ends. The caller only receives one person at a time. So a caller cannot walk two
    departments side by side. After a reorganization, HR asks "what changed?", and
    `first_difference` has to copy both departments into lists to answer. The copy from
    stage two is back.

    GoF implementation issue 1 (who controls the iteration?) says the same: comparing two
    collections is easy with an external iterator and "practically impossible" with an
    internal one.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self._members: list[Employee] = []
        self._units: list[CallbackDepartment] = []

    def add(self, employee: Employee) -> Self:
        self._members.append(employee)
        return self

    def add_unit(self, unit: CallbackDepartment) -> Self:
        self._units.append(unit)
        return self

    def for_each_member(self, action: Callable[[Employee], object]) -> None:
        """Members first, then each sub-department in turn."""
        for employee in self._members:
            action(employee)
        for unit in self._units:
            unit.for_each_member(action)

    def for_each_member_by_level(self, action: Callable[[Employee], object]) -> None:
        """The top level first, then the level below it, and so on."""
        waiting = deque([self])  # append at the end, take from the front
        while waiting:
            department = waiting.popleft()
            for employee in department._members:
                action(employee)
            waiting.extend(department._units)


def sample_company(sales_head: str = "Deniz", exporter: str = "Can",
                   supporter: str = "Elif") -> CallbackDepartment:
    """The small company that stage three and the change report run on."""
    sales = (CallbackDepartment("Sales")
             .add(Employee(sales_head, "head of sales"))
             .add(Employee("Ali", "sales"))
             .add_unit(CallbackDepartment("Export").add(Employee(exporter, "export"))))
    operations = (CallbackDepartment("Operations")
                  .add(Employee("Mert", "head of operations"))
                  .add_unit(CallbackDepartment("Support").add(Employee(supporter, "support"))))
    return (CallbackDepartment("Head office")
            .add(Employee("Ayse", "CEO"))
            .add_unit(sales)
            .add_unit(operations))


def _copied(department: CallbackDepartment) -> list[Employee]:
    """The whole chart, copied into a list, because a callback cannot be paused."""
    everyone: list[Employee] = []
    department.for_each_member(everyone.append)
    return everyone


def first_difference(before: CallbackDepartment, after: CallbackDepartment) -> str | None:
    """Answers HR's question "What changed after the reorganization?" with stage three.

    The report must walk the old chart and the new chart side by side and stop at the first
    place they differ. A callback cannot do that: each department runs its own walk to the
    end. So the report copies both departments into lists first, and then compares the
    lists. This is the copy that stage three was built to avoid.
    """
    old, current = _copied(before), _copied(after)
    for was, now in zip(old, current):
        if was != now:
            return f"{was} -> {now}"
    if len(old) != len(current):
        return "the charts have different sizes"
    return None


def all_differences(before: CallbackDepartment, after: CallbackDepartment) -> list[str]:
    """Every difference. Again both charts are copied whole before anything is compared."""
    old, current = _copied(before), _copied(after)
    changes = [f"{was} -> {now}" for was, now in zip(old, current) if was != now]
    if len(old) != len(current):
        changes.append("the charts have different sizes")
    return changes


def stage_three() -> None:
    """Stage three: the department walks itself and calls the caller back for each person."""
    by_level: list[Employee] = []
    sample_company().for_each_member_by_level(by_level.append)
    print(f"Stage three, level by level: {listed(by_level)}")


def change_report() -> None:
    """HR compares two charts; a callback walks one chart at a time, so both are copied first."""
    before = sample_company()
    after = sample_company("Zeynep", "Burak", "Ece")  # three people are new after the reorganization
    print(f"First change: {first_difference(before, after) or 'none'}")
    print("All changes:")
    for change in all_differences(before, after):
        print(f"  {change}")
    print("A callback walks one chart at a time, so the report first copied both charts whole.")
