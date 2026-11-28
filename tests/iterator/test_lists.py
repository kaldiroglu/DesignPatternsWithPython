"""GoF's list example. The 3 pairs and the 9 pairs are asserted here, from the lists
themselves and from what the four gof runs print.
"""

from typing import get_protocol_members

import pytest
from printed import by

from dev.kaldiroglu.iterator.gof import problem, solution, traverser
from dev.kaldiroglu.iterator.gof.common import NAMES, Employee
from dev.kaldiroglu.iterator.gof.problem import CursorList, pairs_with_one_cursor
from dev.kaldiroglu.iterator.gof.solution import (
    AbstractList,
    ChainList,
    Iterator,
    List,
    ReverseListIterator,
    print_employees,
)
from dev.kaldiroglu.iterator.gof.traverser import ListTraverser, PrintNEmployees


def filled[L: AbstractList[Employee]](employees: L) -> L:
    for name in NAMES:
        employees.append(Employee(name))
    return employees


def test_one_cursor_gives_three_pairs() -> None:
    """a list that walks itself: a loop inside a loop gives 3 pairs, not 9"""
    employees = CursorList[Employee]()
    for name in NAMES:
        employees.append(Employee(name))

    pairs = pairs_with_one_cursor(employees)

    assert len(NAMES) == 3
    assert len(pairs) == 3
    assert pairs == ["Ayse-Ayse", "Ayse-Deniz", "Ayse-Elif"]


def test_two_iterators_give_nine_pairs() -> None:
    """with two iterators, the loop inside a loop gives all 9 pairs"""
    employees = filled(List[Employee]())

    pairs: list[str] = []
    outer = employees.create_iterator()
    outer.first()
    while not outer.is_done():
        inner = employees.create_iterator()
        inner.first()
        while not inner.is_done():
            pairs.append(f"{outer.current_item()}-{inner.current_item()}")
            inner.next()
        outer.next()

    assert len(pairs) == len(NAMES) * len(NAMES)
    assert len(pairs) == 9


def test_problem_run_prints_three_pairs() -> None:
    """the gof-problem run prints 3 pairs, because the inner loop moved the only cursor"""
    assert by(problem.pair_everyone) == [
        "Expected 9 pairs, got 3: [Ayse-Ayse, Ayse-Deniz, Ayse-Elif]",
        "The inner loop moved the only cursor, so the outer loop ended after Ayse.",
    ]


def test_two_iterators_run_prints_nine_pairs() -> None:
    """the gof-two-iterators run prints all 9 pairs"""
    assert by(solution.two_iterators) == [
        ("Two iterators, 9 pairs: [Ayse-Ayse, Ayse-Deniz, Ayse-Elif, Deniz-Ayse, "
         "Deniz-Deniz, Deniz-Elif, Elif-Ayse, Elif-Deniz, Elif-Elif]")]


def test_polymorphic_iteration_run_prints_both_walks() -> None:
    """the gof-polymorphic-iteration run walks a list backwards and walks a chain list"""
    assert by(solution.polymorphic_iteration) == [
        "Backward: [Elif, Deniz, Ayse]",
        "Chain list: [Ayse, Deniz, Elif]",
    ]


def test_internal_iterator_run_stops_after_two() -> None:
    """the gof-internal-iterator run stops after two employees"""
    assert by(traverser.internal_iterator) == [
        "First two: [Ayse, Deniz], walked to the end: False"]


def test_polymorphic_iteration() -> None:
    """the same client walks an array list and a chain list without knowing which it has"""
    for employees in [filled(List[Employee]()), filled(ChainList[Employee]())]:
        assert print_employees(employees.create_iterator()) == ["Ayse", "Deniz", "Elif"]


def test_reverse_iterator() -> None:
    """a reverse iterator walks the same list backwards, and the list did not change"""
    employees = filled(List[Employee]())

    assert print_employees(ReverseListIterator(employees)) == ["Elif", "Deniz", "Ayse"]
    assert print_employees(employees.create_iterator()) == ["Ayse", "Deniz", "Elif"]


def test_current_item_after_the_end() -> None:
    """an iterator past the end refuses to give an item"""
    employees = filled(List[Employee]())
    forward = employees.create_iterator()
    chain = filled(ChainList[Employee]()).create_iterator()
    backward = ReverseListIterator(employees)

    for iterator in [forward, chain, backward]:
        iterator.first()
        while not iterator.is_done():
            iterator.current_item()
            iterator.next()
        with pytest.raises(IndexError, match="the walk is over"):
            iterator.current_item()


def test_print_n_employees_stops_after_n() -> None:
    """the internal iterator stops early when process_item returns False"""
    first_two = PrintNEmployees(filled(List[Employee]()), 2)

    assert first_two.traverse() is False, "the walk stopped early"
    assert first_two.lines == ("Ayse", "Deniz")


def test_a_traverser_that_never_stops() -> None:
    """the internal iterator answers True when it processed every item"""
    seen: list[str] = []

    class Everyone(ListTraverser[Employee]):
        def process_item(self, item: Employee) -> bool:
            seen.append(item.name)
            return True

    assert Everyone(filled(ChainList[Employee]())).traverse() is True
    assert seen == ["Ayse", "Deniz", "Elif"]


def test_lists_grow() -> None:
    """a list holds as many items as are appended, and refuses an index past the end"""
    employees = List[Employee]()
    cursor_list = CursorList[Employee]()
    for i in range(9):
        employees.append(Employee(f"E{i}"))
        cursor_list.append(Employee(f"E{i}"))

    assert len(employees) == 9
    assert len(cursor_list) == 9
    assert employees[8].name == "E8"
    with pytest.raises(IndexError):
        employees[9]


def test_the_iterator_has_gofs_four_operations() -> None:
    """the Iterator protocol has GoF's four operations, and all three iterators have them"""
    assert get_protocol_members(Iterator) == {"first", "next", "is_done", "current_item"}
    employees = filled(List[Employee]())
    for iterator in [employees.create_iterator(), ReverseListIterator(employees),
                     filled(ChainList[Employee]()).create_iterator()]:
        assert isinstance(iterator, Iterator)


def test_the_cursor_is_in_the_list() -> None:
    """before the pattern the list has the four operations; after it, the list has none"""
    walk = {"first", "next", "is_done", "current_item"}

    assert walk <= set(dir(CursorList))
    assert not walk & set(dir(List))
    assert not walk & set(dir(ChainList))
