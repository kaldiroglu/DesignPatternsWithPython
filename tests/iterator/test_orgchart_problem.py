"""The three designs without the pattern: a department that gives out its lists, one that
copies, and one that calls back.
"""

import pytest
from printed import by

from dev.kaldiroglu.iterator.orgchart import callback, copying, open_lists
from dev.kaldiroglu.iterator.orgchart.callback import (
    CallbackDepartment,
    all_differences,
    first_difference,
    sample_company,
)
from dev.kaldiroglu.iterator.orgchart.copying import CopyingDepartment
from dev.kaldiroglu.iterator.orgchart.domain import Employee
from dev.kaldiroglu.iterator.orgchart.open_lists import OpenDepartment, payslips

AYSE = Employee("Ayse", "CEO")
DENIZ = Employee("Deniz", "head of sales")
ALI = Employee("Ali", "sales")
CAN = Employee("Can", "export")
MERT = Employee("Mert", "head of operations")
ELIF = Employee("Elif", "support")

THREE_CHANGES = [
    "Deniz (head of sales) -> Zeynep (head of sales)",
    "Can (export) -> Burak (export)",
    "Elif (support) -> Ece (support)",
]


def callback_company(sales_head: Employee) -> CallbackDepartment:
    """The same company as `solution.sample_company`, built as stage three."""
    export = CallbackDepartment("Export").add(CAN)
    sales = CallbackDepartment("Sales").add(sales_head).add(ALI).add_unit(export)
    support = CallbackDepartment("Support").add(ELIF)
    operations = CallbackDepartment("Operations").add(MERT).add_unit(support)
    return CallbackDepartment("Head office").add(AYSE).add_unit(sales).add_unit(operations)


# ------------------------------------------------------------------ stage one


def test_payroll_pays_everyone_once() -> None:
    """stage one works: payroll gets one payslip for every person"""
    sales = (OpenDepartment("Sales").add(DENIZ).add(ALI)
             .add_unit(OpenDepartment("Export").add(CAN)))
    company = OpenDepartment("Head office").add(AYSE).add_unit(sales)

    assert payslips(company) == ["payslip for Ayse", "payslip for Deniz",
                                 "payslip for Ali", "payslip for Can"]


def test_callers_can_change_the_real_lists() -> None:
    """stage one: callers get the real lists, so any caller can add or remove people"""
    sales = OpenDepartment("Sales").add(DENIZ).add(ALI)

    sales.members.remove(ALI)

    assert payslips(sales) == ["payslip for Deniz"], "a caller removed Ali from the department itself"


def test_stage_one_run_prints() -> None:
    """the stage-one run: a caller removed Ali, and payroll pays Deniz only"""
    assert by(open_lists.stage_one) == [
        "Stage one: a caller removed Ali from the real list. Payroll: [payslip for Deniz]"]


# ------------------------------------------------------------------ stage two


def test_stage_two_gives_an_unchangeable_copy() -> None:
    """stage two: callers get a copy they cannot change, in one order"""
    sales = (CopyingDepartment("Sales").add(DENIZ).add(ALI)
             .add_unit(CopyingDepartment("Export").add(CAN)))
    company = (CopyingDepartment("Head office").add(AYSE).add_unit(sales)
               .add_unit(CopyingDepartment("Operations").add(MERT)))

    everyone = company.everyone()

    assert everyone == (AYSE, DENIZ, ALI, CAN, MERT)
    with pytest.raises(AttributeError):
        everyone.append(ELIF)  # type: ignore[attr-defined]
    assert everyone is not company.everyone(), "every call makes a new copy"


def test_stage_two_run_prints() -> None:
    """the stage-two run: every call makes a new copy"""
    assert by(copying.stage_two) == ["Stage two: every call makes a new copy: True"]


# ------------------------------------------------------------------ stage three


def test_stage_three_walks_in_two_orders() -> None:
    """stage three: no copy, and two orders of walking"""
    company = callback_company(DENIZ)
    by_department: list[Employee] = []
    by_level: list[Employee] = []

    company.for_each_member(by_department.append)
    company.for_each_member_by_level(by_level.append)

    assert by_department == [AYSE, DENIZ, ALI, CAN, MERT, ELIF]
    assert by_level == [AYSE, DENIZ, ALI, MERT, CAN, ELIF]


def test_the_problem_report_finds_the_change() -> None:
    """stage three: the change report finds the new head of sales, but only after copying both charts"""
    zeynep = Employee("Zeynep", "head of sales")

    change = first_difference(callback_company(DENIZ), callback_company(zeynep))

    assert change == "Deniz (head of sales) -> Zeynep (head of sales)"


def test_the_problem_report_finds_all_three_changes() -> None:
    """stage three: the reorganized chart has three new people, and all three are reported"""
    before = sample_company("Deniz")
    after = sample_company("Zeynep", "Burak", "Ece")

    assert first_difference(before, after) == "Deniz (head of sales) -> Zeynep (head of sales)"
    assert all_differences(before, after) == THREE_CHANGES


def test_the_problem_report_handles_equal_and_shorter_charts() -> None:
    """stage three: the change report answers None for equal charts and sees a size change"""
    shorter = CallbackDepartment("Head office").add(AYSE)

    assert first_difference(callback_company(DENIZ), callback_company(DENIZ)) is None
    assert first_difference(callback_company(DENIZ), shorter) == "the charts have different sizes"


def test_stage_three_run_prints() -> None:
    """the stage-three run: the phone book's order, level by level"""
    assert by(callback.stage_three) == [
        ("Stage three, level by level: [Ayse (CEO), Deniz (head of sales), Ali (sales),"
         " Mert (head of operations), Can (export), Elif (support)]")]


def test_change_report_run_prints() -> None:
    """the change-report run prints the first change, then all three, as the solution does"""
    assert by(callback.change_report) == [
        "First change: Deniz (head of sales) -> Zeynep (head of sales)",
        "All changes:",
        *(f"  {change}" for change in THREE_CHANGES),
        "A callback walks one chart at a time, so the report first copied both charts whole.",
    ]
