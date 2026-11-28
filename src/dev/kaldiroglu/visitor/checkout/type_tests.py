"""Stage three: one tax function that tests the type of each item.

Each branch of `tax_of` calls a private function that knows one kind of item, and
`shipping_of` has the same chain of tests. Both are correct for every item the shop sold
when they were written.

What it costs: the last branch charges the standard rate. An item kind added later falls
into that branch with no error. A gift card is taxed 20% and shipped at 10, and nothing
tells the developer that a branch is missing.
"""

from collections.abc import Iterable

from dev.kaldiroglu.visitor.checkout.common import (
    BOOK_SHIPPING,
    BOOK_TAX,
    ELECTRONICS_SHIPPING,
    ELECTRONICS_TAX,
    FOOD_SHIPPING,
    FOOD_TAX,
    STANDARD_SHIPPING,
    STANDARD_TAX,
    Book,
    Electronics,
    Food,
    GiftCard,
    Item,
    three_items,
)


def tax_of(item: Item) -> int:
    """The tax on one item, chosen by a test of its type."""
    if isinstance(item, Book):
        return _tax_of_book(item)
    elif isinstance(item, Food):
        return _tax_of_food(item)
    elif isinstance(item, Electronics):
        return _tax_of_electronics(item)
    else:
        return _standard_tax(item)


def _tax_of_book(book: Book) -> int:
    return book.price * BOOK_TAX // 100


def _tax_of_food(food: Food) -> int:
    return food.price * FOOD_TAX // 100


def _tax_of_electronics(electronics: Electronics) -> int:
    return electronics.price * ELECTRONICS_TAX // 100


def _standard_tax(item: Item) -> int:
    return item.price * STANDARD_TAX // 100


def total_tax(cart: Iterable[Item]) -> int:
    """The tax of the whole cart."""
    return sum(map(tax_of, cart))


def shipping_of(item: Item) -> int:
    """Stage three again, for shipping: the same chain of tests, with the same last branch."""
    if isinstance(item, Book):
        return BOOK_SHIPPING
    elif isinstance(item, Food):
        return FOOD_SHIPPING
    elif isinstance(item, Electronics):
        return ELECTRONICS_SHIPPING
    else:
        return STANDARD_SHIPPING


def total_shipping(cart: Iterable[Item]) -> int:
    """The shipping cost of the whole cart."""
    return sum(map(shipping_of, cart))


def stage_three() -> None:
    """Stage three: type tests give the right tax and shipping for three items."""
    cart = three_items()
    print(f"Stage three, type tests: tax {total_tax(cart)}, shipping {total_shipping(cart)}")


def gift_card() -> None:
    """Stage three after a gift card is added: the else branch charges the standard rates."""
    cart = three_items()
    cart.append(GiftCard("Gift card", 100))
    print("A gift card for 100 is added. It has no tax and is not shipped.")
    print(f"Stage three, type tests: tax {total_tax(cart)}, shipping {total_shipping(cart)}"
          " (the else branch charges the standard rates)")
