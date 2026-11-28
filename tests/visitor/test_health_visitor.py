"""The health check: everyone who has worked more than five years, every manager's
psychological state, and the boss if the boss is over fifty.
"""

import dataclasses
import inspect
import random
import typing
from collections.abc import Iterator

import pytest
from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.visitor.factory.company import (
    Boss,
    Director,
    Employee,
    Engineer,
    HealthVisitor,
    Manager,
    Secretary,
    Visitor,
    health_check,
)


def test_more_than_five_years() -> None:
    """an employee with more than five years is checked, and one with five is not"""
    visitor = HealthVisitor()

    assert by(lambda: Employee(1, "Ayse", 6, "Sales").accept(visitor)) == [
        "Checking the health status of employee: 1 Ayse"]
    assert by(lambda: Engineer(2, "Burhan", 5, "Production", "p").accept(visitor)) == []


def test_managers() -> None:
    """every manager gets a psychological check, and a director is a manager"""
    visitor = HealthVisitor()

    assert by(lambda: Manager(4, "Metin", 14, "Production", "Production").accept(visitor)) == [
        "Checking the psychological status of manager: 4 Metin",
        "Checking the health status of employee: 4 Metin",
    ]
    assert by(lambda: Director(5, "Salih", 3, "Management", "Management", 4500)
              .accept(visitor)) == ["Checking the psychological status of manager: 5 Salih"]


def test_salaries() -> None:
    """salaries are whole numbers: year times 500, plus 3000 for a manager; a director adds
    3000 again and the bonus
    """
    assert Employee(1, "Ali", 6, "Sales").salary == 3000
    assert Manager(4, "Metin", 14, "Production", "Production").salary == 10000
    assert Director(5, "Zeynep", 14, "Management", "Management", 4500).salary == 17500


def test_the_boss() -> None:
    """the boss is checked when over fifty, and not at fifty"""
    visitor = HealthVisitor()

    assert by(lambda: Boss("Memet Emmi", 52).accept(visitor)) == [
        "Checking the health status of boss: Memet Emmi"]
    assert by(lambda: Boss("Young", 50).accept(visitor)) == []


def test_one_visit_for_five_classes() -> None:
    """Boss is not an Employee, and Employee and its four subclasses share one visit method"""
    assert Boss.__bases__ == (object,)
    assert not inspect.isabstract(Employee)
    assert not issubclass(Boss, Employee)

    assert all(issubclass(each, Employee) for each in (Engineer, Secretary, Manager, Director))
    assert issubclass(Director, Manager)

    assert Visitor.__abstractmethods__ == frozenset({"visit_employee", "visit_boss"})
    visited = {name: list(typing.get_type_hints(getattr(Visitor, name)).values())[0]
               for name in Visitor.__abstractmethods__}
    assert visited == {"visit_employee": Employee, "visit_boss": Boss}


def test_the_type_test_comes_back() -> None:
    """with one visit for five classes, the visitor tests isinstance Manager, and only the
    psychological check takes a Manager
    """
    code = tidy_code_of(HealthVisitor)

    assert count_of(code, "isinstance(employee,Manager)") == 1, "one type test"
    assert count_of(code, "isinstance(") == 1
    hints = typing.get_type_hints(HealthVisitor._check_psychological_status)
    assert hints["manager"] is Manager


def test_what_the_classes_show() -> None:
    """department is where a manager works; the department managed cannot be read from
    outside, and every attribute of Employee can be set
    """
    metin = Manager(4, "Metin", 14, "Production", "Quality")

    assert metin.department == "Production", "where the manager works"
    public = [name for name in dir(metin) if not name.startswith("_")]
    assert not [name for name in public if "managed" in name], (
        "nothing public gives the department managed")
    assert metin._department_managed == "Quality"

    for field in dataclasses.fields(Employee):
        setattr(metin, field.name, getattr(metin, field.name))
    assert [field.name for field in dataclasses.fields(Employee)] == [
        "no", "name", "year", "department"]
    assert not Employee.__dataclass_params__.frozen  # type: ignore[attr-defined]


def test_health_check_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """the factory run, with HR's random choices fixed: Metin, Zeynep, Ali, Sevim, Burhan"""
    choices: Iterator[int] = iter([3, 9, 0, 1, 2])
    monkeypatch.setattr(random, "randrange", lambda stop: next(choices))

    assert by(health_check) == [
        "Checking the psychological status of manager: 4 Metin",
        "Checking the health status of employee: 4 Metin",
        "Checking the psychological status of manager: 10 Zeynep",
        "Checking the health status of employee: 10 Zeynep",
        "Checking the health status of employee: 2 Sevim",
        "Checking the health status of boss: Memet Emmi",
    ]
