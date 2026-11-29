"""The bill of materials without the pattern: first that it works, then what it costs to
keep it working.

The first two tests are the fair part: the naive design reaches the same figures as the
Composite. The rest measure the price of keeping those figures right.
"""

import pytest
from printed import by, tidy_code_of

from dev.kaldiroglu.composite.bom import domain, naive_catalog
from dev.kaldiroglu.composite.bom.domain import Money
from dev.kaldiroglu.composite.bom.naive_catalog import NaiveBicycle, naive_city_bicycle
from dev.kaldiroglu.composite.bom.problem import (
    WALKS,
    Part,
    Service,
    list_entries,
    naive_part_count,
    naive_total_cost,
    naive_total_weight_grams,
)


@pytest.fixture
def catalog() -> NaiveBicycle:
    return naive_city_bicycle()


def test_the_naive_design_is_correct(catalog: NaiveBicycle) -> None:
    """the naive design gives the right totals"""
    assert naive_total_cost(catalog.bicycle) == Money("396.00")
    assert naive_total_weight_grams(catalog.bicycle) == 5950
    assert naive_part_count(catalog.bicycle) == 80


def test_the_naive_design_is_correct_at_every_level(catalog: NaiveBicycle) -> None:
    """it is right at every level, not only at the root"""
    assert naive_total_cost(catalog.hub1) == Money("13.70")
    assert naive_total_cost(catalog.wheel1) == Money("85.00")
    assert naive_total_cost(catalog.frame) == Money("168.00")
    assert naive_total_weight_grams(catalog.wheel1) == 1535


def test_operations_become_functions_over_object(catalog: NaiveBicycle) -> None:
    """cost 1: an operation cannot be a method, so it takes any object, and a string is
    accepted by the call and refused only when it runs"""
    anything: object = catalog.wheel1
    assert naive_total_cost(anything) == Money("85.00")

    with pytest.raises(ValueError):
        naive_total_cost("a bicycle, surely?")


def test_the_same_walk_is_written_three_times(catalog: NaiveBicycle) -> None:
    """cost 2: three functions, each with its own type tests and its own walk of both
    lists; they agree today only because they were written with care"""
    assert naive_total_cost(catalog.bicycle) == Money("396.00")  # walk 1
    assert naive_part_count(catalog.bicycle) == 80  # walk 2
    assert naive_total_weight_grams(catalog.bicycle) == 5950  # walk 3

    assert len(WALKS) == 3
    for walk in WALKS:
        code = tidy_code_of(walk)
        assert code.count("isinstance(node,") == 2, walk.__name__  # Part, then Assembly
        assert code.count("in node.sub_assemblies") == 1, walk.__name__


def test_quantities_become_duplicated_list_entries(catalog: NaiveBicycle) -> None:
    """cost 3: no quantities, so every walk visits 85 list entries"""
    assert list_entries(catalog.bicycle) == 85
    # One wheel's parts: the rim, 32 spokes, the tire and the tube.
    assert len(catalog.wheel1.parts) == domain.SPOKES_PER_WHEEL + 3


def test_the_two_wheels_are_different_objects_and_drift_apart(catalog: NaiveBicycle) -> None:
    """cost 4: the two wheels are two objects, and a change to one misses the other"""
    assert catalog.wheel1 is not catalog.wheel2
    assert naive_total_cost(catalog.wheel1) == naive_total_cost(catalog.wheel2)

    catalog.wheel1.add_part(Part.from_spec(domain.SPOKE), 4)  # 32 -> 36 spokes

    assert naive_total_cost(catalog.wheel1) == Money("86.60")
    assert naive_total_cost(catalog.wheel2) == Money("85.00")  # not touched
    # With both wheels changed it would be $399.20.
    assert naive_total_cost(catalog.bicycle) == Money("397.60")


def test_a_new_kind_of_item_breaks_every_existing_client() -> None:
    """cost 5: a service is refused by all three walks"""
    coating = Service.from_spec(domain.POWDER_COATING)

    with pytest.raises(ValueError, match="Service"):
        naive_total_cost(coating)
    with pytest.raises(ValueError):
        naive_part_count(coating)
    with pytest.raises(ValueError):
        naive_total_weight_grams(coating)


# What the runs print


def test_right_answers_prints_the_naive_totals() -> None:
    assert by(naive_catalog.right_answers) == [
        "=== The naive design gets the right answers ===",
        "Bicycle cost:   $396.00",
        "Bicycle weight: 5950 g",
        "Bicycle parts:  80",
    ]


def test_repeated_walks_prints_the_three_walks() -> None:
    assert by(naive_catalog.repeated_walks) == [
        "=== ...but every client re-implements the same walk ===",
        "naive_total_cost         — walk #1",
        "naive_part_count         — walk #2",
        "naive_total_weight_grams — walk #3",
        "Each one branches on isinstance and iterates BOTH child lists.",
    ]


def test_list_entries_prints_85_against_13() -> None:
    assert by(naive_catalog.list_entries_walked) == [
        "=== ...and pays for every duplicated list entry ===",
        "Child-list entries walked per query: 85",
        "(the Composite version walks 13)",
    ]


def test_wheel_drift_prints_the_wrong_total() -> None:
    assert by(naive_catalog.wheel_drift) == [
        "=== ...and cannot share a sub-assembly ===",
        "Are the two wheels the same object? False",
        "Wheel 1 costs $85.00, wheel 2 costs $85.00",
        "Engineering change: 4 more spokes on the wheel...",
        "Wheel 1 now costs $86.60, wheel 2 still costs $85.00",
        "The two wheels have silently drifted apart, and the bicycle now costs $397.60 "
        "instead of the $399.20 it should.",
    ]


def test_new_item_prints_the_error() -> None:
    assert by(naive_catalog.new_item) == [
        "=== ...and breaks when a new kind of item arrives ===",
        "Adding a subcontracted operation: naive_total_cost cannot cost a Service",
        "Every one of the three walks needs a new isinstance branch, and Assembly needs a "
        "third collection.",
    ]
