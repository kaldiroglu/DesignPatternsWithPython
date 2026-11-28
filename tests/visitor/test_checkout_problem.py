"""The three designs without the pattern: each item computes its own tax, one function per
type with `functools.singledispatch`, and one function with type tests.
"""

import inspect
from dataclasses import dataclass

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.visitor.checkout import common, dispatch, methods, type_tests
from dev.kaldiroglu.visitor.checkout.common import (
    Book,
    Electronics,
    Food,
    GiftCard,
    Item,
    three_items,
)


def _with_gift_card() -> list[Item]:
    """The sample cart, and a gift card for 100."""
    return [*three_items(), GiftCard("Gift card", 100)]


def test_the_rates() -> None:
    """the rates are books 5%, food 1% and electronics 20%, and any other item 20%"""
    assert common.BOOK_TAX == 5
    assert common.FOOD_TAX == 1
    assert common.ELECTRONICS_TAX == 20
    assert common.STANDARD_TAX == 20


def test_each_item_computes_its_own_tax() -> None:
    """stage one: each item computes its own tax, 2 + 1 + 100 = 103, and shipping 50"""
    book = methods.Book("Novel", 40)
    food = methods.Food("Coffee", 100)
    electronics = methods.Electronics("Headphones", 500)

    assert (book.tax, food.tax, electronics.tax) == (2, 1, 100)
    assert book.tax + food.tax + electronics.tax == 103
    assert book.shipping_cost + food.shipping_cost + electronics.shipping_cost == 50
    assert book.receipt_line == "Novel 40 (tax 2)"


def test_every_operation_is_on_every_item() -> None:
    """stage one: the item declares three abstract operations, and each of the three item
    classes writes all three
    """
    operations = sorted(methods.Item.__abstractmethods__)

    assert operations == ["receipt_line", "shipping_cost", "tax"]
    for item_class in (methods.Book, methods.Food, methods.Electronics):
        assert set(operations) <= set(vars(item_class)), item_class.__name__


def test_the_fallback_taxes_a_gift_card_at_the_standard_rate() -> None:
    """stage two: Python chooses the function from the item's type when the program runs,
    so the three kinds are taxed correctly, 103; a gift card has no registration and goes
    to the fallback, at the standard rate
    """
    assert dispatch.total_tax(three_items()) == 103
    assert [dispatch.tax_of(item) for item in three_items()] == [2, 1, 100]

    gift_card = GiftCard("Gift card", 100)
    assert dispatch.tax_of.dispatch(GiftCard) is dispatch.tax_of.dispatch(Item), (
        "no function of its own: the fallback")
    assert dispatch.tax_of(gift_card) == gift_card.price * common.STANDARD_TAX // 100
    assert dispatch.total_tax(_with_gift_card()) == 123
    assert set(dispatch.tax_of.registry) == {object, Book, Food, Electronics}


def test_type_tests_are_correct_for_known_items() -> None:
    """stage three: type tests give the correct tax, 103, and shipping, 50, for three items"""
    assert type_tests.total_tax(three_items()) == 103
    assert type_tests.total_shipping(three_items()) == 50


def test_the_gift_card_falls_into_the_else() -> None:
    """stage three: a gift card falls into the else branch, so tax is 123 and shipping 60"""
    assert [type_tests.tax_of(item) for item in _with_gift_card()] == [2, 1, 100, 20]
    assert type_tests.total_tax(_with_gift_card()) == 123
    assert type_tests.total_shipping(_with_gift_card()) == 60


def test_the_item_is_open_to_new_kinds() -> None:
    """stage three's Item is an ordinary class: any module may add a kind, and nothing lists
    the kinds; the tax function has three type tests and an else branch
    """
    @dataclass(frozen=True)
    class Voucher(Item):
        pass

    assert type_tests.tax_of(Voucher("Voucher", 50)) == 10, "taxed at 20%, with no error"
    code = tidy_code_of(type_tests.tax_of)
    assert count_of(code, "isinstance(") == 3
    assert "else:" in code


def test_each_branch_calls_a_private_function() -> None:
    """stage three: each branch calls a private function for one kind of item"""
    private = {
        type_tests._tax_of_book: Book,
        type_tests._tax_of_food: Food,
        type_tests._tax_of_electronics: Electronics,
        type_tests._standard_tax: Item,
    }
    for function, item_class in private.items():
        assert function.__name__.startswith("_")
        parameter = next(iter(inspect.signature(function, eval_str=True).parameters.values()))
        assert parameter.annotation is item_class, function.__name__

    code = tidy_code_of(type_tests.tax_of)
    for call in ("return _tax_of_book(item)", "return _tax_of_food(item)",
                 "return _tax_of_electronics(item)", "return _standard_tax(item)"):
        assert call in code, call


def test_stage_two_run() -> None:
    """the stage-two run: the three kinds are taxed correctly (103), and then a gift card is
    taxed at the standard rate (123)
    """
    assert by(dispatch.stage_two) == [
        "tax_of chooses a function from each item's type when the program runs:",
        "  Novel       40  tax   2",
        "  Coffee     100  tax   1",
        "  Headphones 500  tax 100",
        "  total tax 103",
        "A gift card for 100 is added. No function is registered for it, so the fallback"
        " charges the standard rate:",
        "  Novel       40  tax   2",
        "  Coffee     100  tax   1",
        "  Headphones 500  tax 100",
        "  Gift card  100  tax  20",
        "  total tax 123",
    ]


def test_stage_three_run() -> None:
    """the stage-three run prints tax 103 and shipping 50 for three items"""
    assert by(type_tests.stage_three) == ["Stage three, type tests: tax 103, shipping 50"]


def test_gift_card_run() -> None:
    """the gift-card run prints tax 123 and shipping 60 once a gift card is added"""
    assert by(type_tests.gift_card) == [
        "A gift card for 100 is added. It has no tax and is not shipped.",
        "Stage three, type tests: tax 123, shipping 60 (the else branch charges the standard"
        " rates)",
    ]


def test_stage_one_run() -> None:
    """the stage-one run prints each item's line, then tax 103 and shipping 50"""
    assert by(methods.stage_one) == [
        "Novel 40 (tax 2)",
        "Coffee 100 (tax 1)",
        "Headphones 500 (tax 100)",
        "Tax 103, shipping 50",
        "Three operations, written in each of the three item classes.",
    ]

