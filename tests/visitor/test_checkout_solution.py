"""The checkout with visitors, and the same check with a union of item classes and a
`match` statement.
"""

import dataclasses
import inspect
import typing

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.visitor.checkout import matching
from dev.kaldiroglu.visitor.checkout.solution import (
    Book,
    Checkout,
    Electronics,
    Food,
    GiftCard,
    Item,
    ItemVisitor,
    ReceiptLineVisitor,
    ShippingVisitor,
    TaxVisitor,
    visitors,
)

ITEMS = [Book, Food, Electronics, GiftCard]
VISITS = ["visit_book", "visit_food", "visit_electronics", "visit_gift_card"]


def _three_items() -> Checkout:
    return Checkout([Book("Novel", 40), Food("Coffee", 100), Electronics("Headphones", 500)])


def _with_gift_card() -> Checkout:
    return Checkout([Book("Novel", 40), Food("Coffee", 100), Electronics("Headphones", 500),
                     GiftCard("Gift card", 100)])


def test_the_tax() -> None:
    """visitors give tax 103 for three items, and still 103 with a gift card"""
    assert _three_items().total(TaxVisitor()) == 103
    assert _with_gift_card().total(TaxVisitor()) == 103
    assert GiftCard("Gift card", 100).accept(TaxVisitor()) == 0


def test_the_shipping() -> None:
    """visitors give shipping 50 with a gift card, because a gift card is not shipped"""
    assert _three_items().total(ShippingVisitor()) == 50
    assert _with_gift_card().total(ShippingVisitor()) == 50


def test_a_visitor_returns_what_it_needs() -> None:
    """one visitor returns numbers and another returns text, over the same items"""
    assert _with_gift_card().lines(ReceiptLineVisitor()) == [
        "Book        Novel 40",
        "Food        Coffee 100",
        "Electronics Headphones 500",
        "Gift card   Gift card 100 (sent by e-mail)",
    ]


def test_double_dispatch() -> None:
    """accept calls the visit method for the item's own class"""
    class Names(ItemVisitor[str]):
        def visit_book(self, book: Book) -> str:
            return "book"

        def visit_food(self, food: Food) -> str:
            return "food"

        def visit_electronics(self, electronics: Electronics) -> str:
            return "electronics"

        def visit_gift_card(self, gift_card: GiftCard) -> str:
            return "gift card"

    cart: list[Item] = [Book("a", 1), Food("b", 1), Electronics("c", 1), GiftCard("d", 1)]

    assert [item.accept(Names()) for item in cart] == ["book", "food", "electronics",
                                                       "gift card"]


def test_one_visit_per_item() -> None:
    """ItemVisitor declares one abstract visit method for each of the four items, and no
    other method, so a visitor without visit_gift_card cannot be created
    """
    declared = [name for name, member in vars(ItemVisitor).items()
                if inspect.isfunction(member)]

    assert declared == VISITS
    assert ItemVisitor.__abstractmethods__ == frozenset(VISITS), (
        "no method with a body, so every visitor must write each one")
    visited = [list(typing.get_type_hints(getattr(ItemVisitor, name)).values())[0]
               for name in VISITS]
    assert visited == ITEMS


def test_every_visitor_is_finished() -> None:
    """every concrete visitor writes all four visit methods itself"""
    for visitor in (TaxVisitor, ShippingVisitor, ReceiptLineVisitor):
        assert set(VISITS) <= set(vars(visitor)), visitor.__name__
        assert not inspect.isabstract(visitor), visitor.__name__


def test_no_type_tests() -> None:
    """the visitors and the checkout have no type tests and no match"""
    for owner in (TaxVisitor, ShippingVisitor, ReceiptLineVisitor, Checkout):
        code = tidy_code_of(owner)
        assert "isinstance(" not in code, owner.__name__
        assert "type(" not in code, owner.__name__
        assert "match " not in code, owner.__name__


def test_the_union_of_items() -> None:
    """the matching Item is a union of exactly four classes, each a frozen dataclass"""
    members = typing.get_args(matching.Item.__value__)

    assert members == (matching.Book, matching.Food, matching.Electronics, matching.GiftCard)
    for member in members:
        assert dataclasses.is_dataclass(member), member.__name__
        assert member.__dataclass_params__.frozen, member.__name__  # type: ignore[attr-defined]


def test_the_match() -> None:
    """the match has a case for each of the four classes and no default, only
    assert_never, and the tax is 103
    """
    code = tidy_code_of(matching.tax_of)
    cases = [line.strip() for line in code.splitlines() if line.strip().startswith("case ")]

    assert cases == ["case Book():", "case Food():", "case Electronics():",
                     "case GiftCard():", "case _:"]
    after_default = code.split("case _:")[1].split()
    assert after_default == ["assert_never(item)"], "the last case only calls assert_never"
    assert count_of(code, "return") == 4

    cart: list[matching.Item] = [matching.Book("Novel", 40), matching.Food("Coffee", 100),
                                 matching.Electronics("Headphones", 500),
                                 matching.GiftCard("Gift card", 100)]
    assert matching.total_tax(cart) == 103
    assert matching.total_tax(cart[:3]) == 103


def test_the_element_declares_data_and_accept() -> None:
    """the Element declares what every item has: a name, a price and accept, and no job"""
    assert [field.name for field in dataclasses.fields(Item)] == ["name", "price"]
    assert Item.__abstractmethods__ == frozenset({"accept"})
    declared = [name for name, member in vars(Item).items() if inspect.isfunction(member)
                and not name.startswith("__")]
    assert declared == ["accept"]


def test_checkout_run() -> None:
    """the checkout run prints tax 103 and shipping 50 for a cart with a gift card, then the
    receipt
    """
    assert by(visitors) == [
        "Visitors: tax 103, shipping 50",
        "Receipt",
        "  Book        Novel 40",
        "  Food        Coffee 100",
        "  Electronics Headphones 500",
        "  Gift card   Gift card 100 (sent by e-mail)",
    ]


def test_match_run() -> None:
    """the checkout-match run prints each item's tax and a total of 103"""
    assert by(matching.tax_by_match) == [
        "Novel 40: tax 2",
        "Coffee 100: tax 1",
        "Headphones 500: tax 100",
        "Gift card 100: tax 0",
        "Total tax: 103",
    ]
