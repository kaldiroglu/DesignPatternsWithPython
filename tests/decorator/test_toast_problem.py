"""The toast shop without the pattern: the prices are right, and the tests measure what the
class-per-combination design costs to keep them right.
"""

import inspect
from itertools import product

from printed import by

from dev.kaldiroglu.decorator.toast import problem
from dev.kaldiroglu.decorator.toast.problem import (
    TOPPING_COUNT,
    AbstractToast,
    CheeseSausageToast,
    CheeseToast,
    CheeseTomatoToast,
    SausageToast,
    SausageTomatoToast,
    Toast,
)


def test_the_menu_prices_are_correct() -> None:
    """the menu prices are all correct, which is why the design passes review"""
    assert [toast.calculate_price() for toast in problem.menu()] == [8, 10, 8, 10, 11]
    assert [type(toast) for toast in problem.menu()] == [
        CheeseToast, CheeseTomatoToast, SausageToast, SausageTomatoToast, CheeseSausageToast]


def test_the_price_of_tomato_is_written_twice() -> None:
    """the price of tomato is stored twice, in two classes that cannot share it"""
    on_cheese = CheeseTomatoToast().calculate_price() - CheeseToast().calculate_price()
    on_sausage = SausageTomatoToast().calculate_price() - SausageToast().calculate_price()

    assert on_cheese == on_sausage == 2
    assert not any("Tomato" == name for name in vars(problem))  # no class holds it once


def test_cheese_and_sausage_copy_both_prices() -> None:
    """cheese and sausage together do not take their prices from either parent, so the
    numbers were copied"""
    assert CheeseSausageToast.__bases__ == (AbstractToast,)
    assert not issubclass(CheeseSausageToast, CheeseToast)
    assert not issubclass(CheeseSausageToast, SausageToast)


def test_two_bases_would_give_one_price() -> None:
    """a class with both parents as bases takes one parent's price: each price already
    includes the bread, so neither can be added to the other"""

    class BothParents(CheeseToast, SausageToast):
        name = "Cheese sausage toast"

    assert BothParents().calculate_price() == CheeseToast().calculate_price() == 8
    assert BothParents().calculate_price() != CheeseSausageToast().calculate_price()


def test_a_class_per_combination_is_thirty_one_classes() -> None:
    """a class per combination of five toppings is 31 classes, counted by listing them"""
    with_a_topping = [chosen for chosen in product((False, True), repeat=TOPPING_COUNT)
                      if any(chosen)]

    assert problem.combinations(TOPPING_COUNT) == len(with_a_topping) == 31
    assert len(problem.menu()) == 5


def test_a_toast_has_no_way_to_take_a_topping() -> None:
    """toppings are fixed by the class, so nothing can be added after the toast is made"""
    ordered = CheeseToast()
    public = [name for name, _ in inspect.getmembers(ordered) if not name.startswith("_")]

    assert ordered.calculate_price() == 8
    assert public == ["calculate_price", "name"]
    assert isinstance(ordered, Toast)


# What the runs print


def test_problem_show_menu_prints_the_slide() -> None:
    """the menu, one line per class"""
    assert by(problem.show_menu) == [
        "The menu, one class per item:",
        "  Cheese toast = 8",
        "  Cheese tomato toast = 10",
        "  Sausage toast = 8",
        "  Sausage tomato toast = 10",
        "  Cheese sausage toast = 11",
    ]


def test_problem_cannot_sell_prints_the_slide() -> None:
    """what the menu cannot sell"""
    assert by(problem.cannot_sell) == [
        "What the shop cannot sell:",
        "  cheese + ketchup            no class",
        "  sausage + tomato + salad    no class",
        "  tomato added to a sausage toast, at the counter, after ordering",
        "                              no class, and no way to write one",
        "",
        "Adding a topping is a code change. Adding it to an order already",
        "placed means making a new toast: a toast's toppings are fixed by its",
        "class, and its class was chosen when the toast was made.",
    ]


def test_problem_count_combinations_prints_the_slide() -> None:
    """the counting argument, and its self-check"""
    assert by(problem.count_combinations) == [
        "With 5 toppings, a class per combination is 2^5 - 1 = 31 classes.",
        "This module has 5, and one of those five items already needed",
        "hand-copied prices, because each parent's price includes the bread.",
        "",
        "self-check: prices as expected",
    ]
