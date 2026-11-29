"""The two bill-of-materials designs side by side.

The first test is the fair one: built from the same figures in `domain`, both designs reach
the same answers, so the naive design is not a straw man. The others measure the
difference that is real: how much structure each design walks, and what happens when the
product changes.
"""

import pytest

from dev.kaldiroglu.composite.bom import domain, problem
from dev.kaldiroglu.composite.bom.domain import Money
from dev.kaldiroglu.composite.bom.naive_catalog import NaiveBicycle, naive_city_bicycle
from dev.kaldiroglu.composite.bom.problem import (
    list_entries,
    naive_part_count,
    naive_total_cost,
    naive_total_weight_grams,
)
from dev.kaldiroglu.composite.bom.product_catalog import Bicycle, city_bicycle, lines_walked


@pytest.fixture
def naive() -> NaiveBicycle:
    return naive_city_bicycle()


@pytest.fixture
def composite() -> Bicycle:
    return city_bicycle()


def test_both_designs_agree(naive: NaiveBicycle, composite: Bicycle) -> None:
    """both designs give exactly the same answers"""
    assert naive_total_cost(naive.bicycle) == composite.bicycle.total_cost
    assert naive_total_weight_grams(naive.bicycle) == composite.bicycle.total_weight_grams
    assert naive_part_count(naive.bicycle) == composite.bicycle.part_count

    assert composite.bicycle.total_cost == Money("396.00")
    assert composite.bicycle.total_weight_grams == 5950
    assert composite.bicycle.part_count == 80


def test_the_composite_structure_is_far_smaller_to_walk(
        naive: NaiveBicycle, composite: Bicycle) -> None:
    """the naive walk visits 85 child entries; the Composite walk visits 13 lines"""
    assert list_entries(naive.bicycle) == 85
    assert lines_walked(composite.bicycle) == 13


def test_only_the_composite_design_can_share(naive: NaiveBicycle, composite: Bicycle) -> None:
    """the naive design needs two wheel objects; the Composite design needs one, on one
    line with a quantity of 2"""
    assert naive.wheel1 is not naive.wheel2

    wheel_line = next(line for line in composite.bicycle.lines
                      if line.component.part_number == "WHEEL-ASM")
    assert wheel_line.component is composite.wheel
    assert wheel_line.quantity == domain.WHEELS_PER_BICYCLE


def test_an_engineering_change_is_right_in_one_design_and_wrong_in_the_other(
        naive: NaiveBicycle, composite: Bicycle) -> None:
    """36 spokes on each wheel instead of 32: right at once with one wheel, wrong by one
    wheel's spokes with two, until someone remembers the second wheel"""
    naive.wheel1.add_part(problem.Part.from_spec(domain.SPOKE), 4)
    composite.wheel.change_quantity(composite.spoke, 36)

    assert composite.bicycle.total_cost == Money("399.20")
    assert naive_total_cost(naive.bicycle) == Money("397.60")

    naive.wheel2.add_part(problem.Part.from_spec(domain.SPOKE), 4)
    assert naive_total_cost(naive.bicycle) == Money("399.20")
