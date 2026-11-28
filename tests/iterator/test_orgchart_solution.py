"""The department that gives out iterators. Every line the two solution runs print, and
every figure about the two orders, is asserted here.
"""

from collections.abc import Iterable, Iterator

import pytest
from printed import by, code_of, tidy_code_of

from dev.kaldiroglu.iterator.orgchart import iterator_classes, solution
from dev.kaldiroglu.iterator.orgchart.domain import Employee
from dev.kaldiroglu.iterator.orgchart.iterator_classes import (
    DepthFirstIterator,
    LevelOrderIterator,
)
from dev.kaldiroglu.iterator.orgchart.solution import (
    Department,
    all_differences,
    first_difference,
    sample_company,
)

THREE_CHANGES = [
    "Deniz (head of sales) -> Zeynep (head of sales)",
    "Can (export) -> Burak (export)",
    "Elif (support) -> Ece (support)",
]


def walk(employees: Iterable[Employee]) -> list[str]:
    return [str(employee) for employee in employees]


def test_two_orders_run_prints() -> None:
    """the two-orders run prints the two orders the two-orders slide quotes"""
    assert by(solution.two_orders) == [
        "Department by department:",
        "  Ayse (CEO)",
        "  Deniz (head of sales)",
        "  Ali (sales)",
        "  Can (export)",
        "  Mert (head of operations)",
        "  Elif (support)",
        "Level by level:",
        "  Ayse (CEO)",
        "  Deniz (head of sales)",
        "  Ali (sales)",
        "  Mert (head of operations)",
        "  Can (export)",
        "  Elif (support)",
    ]


def test_change_report_run_prints() -> None:
    """the change-report run prints the first change, then all three"""
    assert by(solution.change_report) == [
        "First change: Deniz (head of sales) -> Zeynep (head of sales)",
        "All changes:",
        *(f"  {change}" for change in THREE_CHANGES),
    ]


def test_the_two_orders_differ_in_rows_four_and_five() -> None:
    """the two orders differ only in rows 4 and 5: Can is one level lower than Mert"""
    company = sample_company()

    by_department = walk(company)
    by_level = walk(company.by_level())

    assert len(by_department) == len(by_level) == 6
    differing = [row for row, (a, b) in enumerate(zip(by_department, by_level), start=1) if a != b]
    assert differing == [4, 5]
    assert by_department[3] == "Can (export)"
    assert by_level[3] == "Mert (head of operations)"


def test_two_charts_walked_side_by_side_with_zip() -> None:
    """zip walks the old chart and the new chart side by side: what the callback could not do"""
    company = sample_company()
    reorganized = sample_company("Zeynep", "Burak", "Ece")

    changes = [f"{was} -> {now}" for was, now in zip(company, reorganized) if was != now]

    assert changes == THREE_CHANGES


def test_the_report_finds_the_new_head_of_sales() -> None:
    """the change report moves two iterators together and stops at the first difference"""
    change = first_difference(sample_company("Deniz"), sample_company("Zeynep"))

    assert change == "Deniz (head of sales) -> Zeynep (head of sales)"


def test_the_first_difference_stops_at_the_first_of_three() -> None:
    """with three people new, the first difference is still only the head of sales"""
    assert (first_difference(sample_company("Deniz"), sample_company("Zeynep", "Burak", "Ece"))
            == "Deniz (head of sales) -> Zeynep (head of sales)")


def test_the_first_difference_reads_no_further() -> None:
    """the report stops at the first difference: it reads two people of each chart, not six"""
    read: list[str] = []

    def reading(chart: Department, label: str) -> Iterator[Employee]:
        for employee in chart:
            read.append(f"{label} {employee.name}")
            yield employee

    first_difference(reading(sample_company("Deniz"), "old"),
                     reading(sample_company("Zeynep"), "new"))

    assert read == ["old Ayse", "new Ayse", "old Deniz", "new Zeynep"]


def test_all_differences_finds_all_three() -> None:
    """all differences walks both charts to the end and finds the three new people"""
    assert all_differences(sample_company("Deniz"), sample_company("Zeynep", "Burak", "Ece")) \
        == THREE_CHANGES
    assert all_differences(sample_company("Deniz"), sample_company("Deniz")) == []
    assert all_differences(sample_company("Deniz"),
                           Department("Head office").add(Employee("Ayse", "CEO"))) \
        == ["the charts have different sizes"]


def test_the_report_handles_equal_and_shorter_charts() -> None:
    """the change report answers None for equal charts and sees a size change either way"""
    shorter = Department("Head office").add(Employee("Ayse", "CEO"))

    assert first_difference(sample_company("Deniz"), sample_company("Deniz")) is None
    assert first_difference(sample_company("Deniz"), shorter) == "the charts have different sizes"
    assert first_difference(shorter, sample_company("Deniz")) == "the charts have different sizes"


def test_two_iterators_do_not_disturb_each_other() -> None:
    """two iterators over the same department keep their own positions"""
    company = sample_company()
    first = iter(company)
    second = iter(company)

    next(first)
    next(first)
    next(first)

    assert str(next(second)) == "Ayse (CEO)"
    assert str(next(first)) == "Can (export)"


def test_the_department_gives_out_no_lists() -> None:
    """the department has no public member that gives out its members or sub-departments"""
    company = sample_company()
    public = {name for name in dir(company) if not name.startswith("_")}

    assert public == {"name", "add", "add_unit", "by_level"}
    assert not [name for name in public if isinstance(getattr(company, name), list | tuple)]


def test_the_iterator_reads_the_live_department() -> None:
    """nothing is copied: a person added to a department the walk has not reached yet is seen"""
    later = Department("Later").add(Employee("Elif", "support"))
    company = Department("Head office").add(Employee("Ayse", "CEO")).add_unit(later)
    walk_on = iter(company)

    assert str(next(walk_on)) == "Ayse (CEO)"
    later.add(Employee("Mert", "support"))

    assert str(next(walk_on)) == "Elif (support)"
    assert str(next(walk_on)) == "Mert (support)"
    assert next(walk_on, None) is None


def test_adding_during_the_walk_fails() -> None:
    """adding to the department the walk is reading raises RuntimeError on the next step"""
    sales = Department("Sales").add(Employee("Deniz", "head of sales")).add(Employee("Ali", "sales"))
    walk_on = iter(sales)
    next(walk_on)

    sales.add(Employee("Can", "sales"))

    with pytest.raises(RuntimeError, match="Sales changed during iteration"):
        next(walk_on)


def test_both_walks_end_cleanly() -> None:
    """a walk past the last person raises StopIteration, in both orders"""
    empty = Department("Empty").add_unit(Department("Also empty"))

    assert list(empty) == []
    with pytest.raises(StopIteration):
        next(iter(empty))
    with pytest.raises(StopIteration):
        next(empty.by_level())


def test_the_department_works_with_the_language() -> None:
    """because the department is iterable, `in`, `list`, `min` and `next` work on it"""
    company = sample_company()

    assert Employee("Can", "export") in company
    assert Employee("Zeynep", "head of sales") not in company
    assert len(list(company)) == 6
    assert min(employee.name for employee in company) == "Ali"
    assert next(employee for employee in company.by_level() if employee.role == "export").name == "Can"


def test_the_walks_copy_nothing() -> None:
    """the department and the report hold no copy of a chart: no list(), tuple() or copy"""
    department = tidy_code_of(Department)
    report = tidy_code_of(first_difference) + tidy_code_of(all_differences)

    for copying in ["list(", "tuple(", "copy", "sorted("]:
        assert copying not in department, f"{copying} in Department"
        assert copying not in report, f"{copying} in the change report"
    assert code_of(first_difference).count("zip") == 1
    assert code_of(all_differences).count("zip") == 1


# ------------------------------------------------------------ the same walks as classes


def test_the_iterator_classes_give_the_same_orders() -> None:
    """DepthFirstIterator and LevelOrderIterator walk in the same orders as the generators"""
    company = sample_company()

    assert list(DepthFirstIterator(company)) == list(company)
    assert list(LevelOrderIterator(company)) == list(company.by_level())


def test_the_iterator_classes_follow_the_protocol() -> None:
    """both classes and both generators are iterators: __iter__ and __next__"""
    company = sample_company()

    for walk_on in [DepthFirstIterator(company), LevelOrderIterator(company),
                    iter(company), company.by_level()]:
        assert isinstance(walk_on, Iterator)
        assert iter(walk_on) is walk_on


def test_two_class_iterators_keep_their_own_positions() -> None:
    """the position is in the iterator object, so two of them do not disturb each other"""
    company = sample_company()
    first, second = DepthFirstIterator(company), DepthFirstIterator(company)

    for _ in range(3):
        next(first)

    assert str(next(second)) == "Ayse (CEO)"
    assert str(next(first)) == "Can (export)"
    assert list(first) == [Employee("Mert", "head of operations"), Employee("Elif", "support")]
    with pytest.raises(StopIteration):
        next(first)


def test_iterator_classes_run_prints() -> None:
    """the iterator-classes run: the classes give the same orders as the generators"""
    assert by(iterator_classes.walk_with_classes) == [
        "With DepthFirstIterator: Ayse, Deniz, Ali, Can, Mert, Elif",
        "Same order as iter(company): yes",
        "With LevelOrderIterator: Ayse, Deniz, Ali, Mert, Can, Elif",
        "Same order as company.by_level(): yes",
    ]
