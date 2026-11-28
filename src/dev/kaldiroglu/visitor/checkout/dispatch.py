"""Stage two: one tax function, with one function registered for each kind of item.

`tax_of` is a `functools.singledispatch` function. Python chooses the function from the
type the object has when the program runs, so a book in a list of items still goes to
`_tax_of_book`. The three kinds the checkout knows are taxed correctly, and the tax rules
are in one place while the items stay data.

What it costs: the function that `singledispatch` decorates is the fallback, and it is
called for every type with no registration of its own. A gift card, added later by the
catalog team, has none. It goes to the fallback and is taxed at the standard rate, 20%,
with no error. Nothing tells the developer that a registration is missing.
"""

from collections.abc import Iterable
from functools import singledispatch

from dev.kaldiroglu.visitor.checkout.common import (
    BOOK_TAX,
    ELECTRONICS_TAX,
    FOOD_TAX,
    STANDARD_TAX,
    Book,
    Electronics,
    Food,
    GiftCard,
    Item,
    three_items,
)


@singledispatch
def tax_of(item: Item) -> int:
    """The fallback: an item with no function of its own is taxed at the standard rate."""
    return item.price * STANDARD_TAX // 100


@tax_of.register
def _tax_of_book(book: Book) -> int:
    return book.price * BOOK_TAX // 100


@tax_of.register
def _tax_of_food(food: Food) -> int:
    return food.price * FOOD_TAX // 100


@tax_of.register
def _tax_of_electronics(electronics: Electronics) -> int:
    return electronics.price * ELECTRONICS_TAX // 100


def total_tax(cart: Iterable[Item]) -> int:
    """The tax of the whole cart."""
    return sum(tax_of(item) for item in cart)


def _print_taxes(cart: list[Item]) -> None:
    for item in cart:
        print(f"  {item.name:<10} {item.price:3d}  tax {tax_of(item):3d}")
    print(f"  total tax {total_tax(cart)}")


def stage_two() -> None:
    """Stage two: one function per type, and a gift card silently falls to the fallback."""
    cart = three_items()
    print("tax_of chooses a function from each item's type when the program runs:")
    _print_taxes(cart)

    cart.append(GiftCard("Gift card", 100))
    print("A gift card for 100 is added. No function is registered for it,"
          " so the fallback charges the standard rate:")
    _print_taxes(cart)
