"""The toast shop with the Decorator: one class for each topping, wrapped around bread."""

import pytest
from printed import by, held_by

from dev.kaldiroglu.decorator.toast import problem, solution
from dev.kaldiroglu.decorator.toast.solution import (
    Cheese,
    Ketchup,
    Promotion,
    Salad,
    Sausage,
    Toastable,
    ToastBread,
    Tomato,
    Topping,
    ayvalik_toast,
)

STUDENT = "student discount"


def test_a_topped_toast_is_a_toast() -> None:
    """a topping is a Toastable, so a topped toast goes wherever a plain one goes"""
    bread = ToastBread()
    topped = Cheese(bread)

    assert isinstance(bread, Toastable)
    assert isinstance(topped, Toastable)
    assert isinstance(topped.component, Toastable)
    assert topped.component is bread


def test_the_price_adds_up_through_the_chain() -> None:
    """the price is the sum of the chain, worked out by forwarding"""
    assert ToastBread().calculate_price() == 5
    assert ayvalik_toast().calculate_price() == 16
    assert [topping.price for topping in ayvalik_toast().toppings] == [3, 3, 2, 1, 2]
    assert 5 + sum(topping.price for topping in ayvalik_toast().toppings) == 16


def test_the_toppings_come_back_innermost_first() -> None:
    """toppings come back innermost first"""
    assert [topping.name for topping in ayvalik_toast().toppings] == [
        "Cheddar cheese", "Sucuk sausage", "Tomato", "Ketchup", "Russian salad"]


def test_the_toppings_cannot_be_changed_by_a_caller() -> None:
    """`toppings` is a tuple made on each call, so a caller cannot change the toast"""
    toast = ayvalik_toast()
    first = toast.toppings

    assert isinstance(first, tuple)
    with pytest.raises(AttributeError):
        first.clear()  # type: ignore[attr-defined]
    assert len(toast.toppings) == 5
    assert toast.toppings is not first


def test_a_topping_holds_only_the_toast_under_it() -> None:
    """the decorator keeps no collection of its own: it holds its component and nothing
    else"""
    bread = ToastBread()

    assert held_by(Cheese(bread)) == [bread]


def test_the_same_topping_twice() -> None:
    """the same topping can be added twice, which no class per combination allows"""
    assert Cheese(Cheese(ToastBread())).calculate_price() == 11
    assert Cheese(Cheese(Cheese(ToastBread()))).calculate_price() == 14


def test_a_decorator_may_multiply_and_its_place_changes_the_bill() -> None:
    """a decorator may multiply rather than add, and its place changes the bill"""
    outside = Promotion(ayvalik_toast(), STUDENT, 25)
    inside = Salad(Ketchup(Tomato(Sausage(Cheese(Promotion(ToastBread(), STUDENT, 25))))))

    assert outside.calculate_price() == 16 * 75 // 100 == 12  # 25% off the whole toast
    assert inside.calculate_price() == 5 * 75 // 100 + 11 == 14  # 25% off the bread alone


def test_a_promotion_is_not_a_topping() -> None:
    """a promotion joins the chain without being a topping"""
    discounted = Promotion(ayvalik_toast(), STUDENT, 25)

    assert discounted.calculate_price() == 12
    assert len(discounted.toppings) == 5
    assert not issubclass(Promotion, Topping)
    assert isinstance(discounted, Toastable)


def test_a_promotion_refuses_to_change() -> None:
    """a promotion is a frozen value: its discount cannot be changed after it is made"""
    discounted = Promotion(ToastBread(), STUDENT, 25)

    with pytest.raises(AttributeError):
        discounted.percentage_off = 90  # type: ignore[misc]


def test_each_bread_keeps_its_own_name() -> None:
    """each ToastBread keeps its own name and price"""
    first, second = ToastBread("Sourdough", 6), ToastBread("Rye", 7)

    assert (first.name, first.calculate_price()) == ("Sourdough", 6)
    assert (second.name, second.calculate_price()) == ("Rye", 7)


def test_five_topping_classes_replace_thirty_one() -> None:
    """five topping classes replace the 31 classes of one per combination, counted from the
    module"""
    toppings = [value for value in vars(solution).values()
                if isinstance(value, type) and issubclass(value, Topping) and value is not Topping]

    assert toppings == [Cheese, Sausage, Tomato, Ketchup, Salad]
    assert problem.combinations(len(toppings)) == 31


# What the runs print


def test_solution_step_by_step_prints_the_slide() -> None:
    """the price climbing from 5 to 16, then the five toppings"""
    assert by(solution.step_by_step) == [
        "Building an Ayvalik toast, one topping at a time:",
        "  bare bread          5",
        "  + cheddar cheese    8",
        "  + sucuk sausage     11",
        "  + tomato            13",
        "  + ketchup           14",
        "  + Russian salad     16",
        "    Topping [name=Cheddar cheese, price=3]",
        "    Topping [name=Sucuk sausage, price=3]",
        "    Topping [name=Tomato, price=2]",
        "    Topping [name=Ketchup, price=1]",
        "    Topping [name=Russian salad, price=2]",
    ]


def test_solution_one_expression_prints_the_slide() -> None:
    """the whole toast in one expression: 16"""
    assert by(solution.one_expression) == [
        "",
        "The whole Ayvalik toast at once: 16",
        "    Topping [name=Cheddar cheese, price=3]",
        "    Topping [name=Sucuk sausage, price=3]",
        "    Topping [name=Tomato, price=2]",
        "    Topping [name=Ketchup, price=1]",
        "    Topping [name=Russian salad, price=2]",
    ]


def test_solution_double_cheese_prints_the_slide() -> None:
    """double cheese: 11"""
    assert by(solution.double_cheese) == [
        "",
        "Double cheese: 11  (bread 5 + cheese 3 + cheese 3)",
        "  A decorator wraps a Toastable, and a decorated toast is one too,",
        "  so nothing stops the same topping being applied again.",
    ]


def test_solution_promotion_position_prints_the_slide() -> None:
    """the discount outermost (12) and innermost (14)"""
    assert by(solution.promotion_position) == [
        "",
        "A 25% discount, same toast, two positions in the chain:",
        "  outermost, so it discounts everything   12",
        "  innermost, so it discounts only bread   14",
        "  Order is a design decision, not a detail. The solution makes it",
        "  visible and cheap to change; the problem module made it neither.",
    ]


def test_all_four_prints_the_four_runs_and_the_check() -> None:
    """the four runs in order, then a self-check that passes"""
    assert by(solution.all_four) == [
        *by(solution.step_by_step), *by(solution.one_expression),
        *by(solution.double_cheese), *by(solution.promotion_position),
        "", "self-check: all prices as expected",
    ]
