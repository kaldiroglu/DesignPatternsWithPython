"""The same check without the pattern: a union of item classes and a `match` statement.

The four items are frozen dataclasses with no common base class, and `Item` is a type
alias for their union: `Book | Food | Electronics | GiftCard`. `tax_of` is one `match`
statement with a case for each class. Its last case calls `typing.assert_never`. A type
checker such as mypy knows every class of the union, so it reports a `match` that misses
one: the item that reaches `assert_never` is then a `GiftCard`, not `Never`. That is the
same check as the visitor's abstract methods, without `accept` and the visit methods.

This is what new Python code usually needs.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import assert_never


@dataclass(frozen=True)
class Book:
    name: str
    price: int


@dataclass(frozen=True)
class Food:
    name: str
    price: int


@dataclass(frozen=True)
class Electronics:
    name: str
    price: int


@dataclass(frozen=True)
class GiftCard:
    name: str
    price: int


type Item = Book | Food | Electronics | GiftCard
"""Every kind of item, listed in one place."""


def tax_of(item: Item) -> int:
    """The tax rule as one `match`. Its last case is not a default: it is `assert_never`,
    which a type checker reports when a kind of item has no case.
    """
    match item:
        case Book():
            return item.price * 5 // 100
        case Food():
            return item.price * 1 // 100
        case Electronics():
            return item.price * 20 // 100
        case GiftCard():
            return 0
        case _:
            assert_never(item)


def total_tax(cart: Iterable[Item]) -> int:
    """The tax of the whole cart."""
    return sum(map(tax_of, cart))


def tax_by_match() -> None:
    """The same check without the pattern: a union of item classes and a `match`."""
    cart: list[Item] = [Book("Novel", 40), Food("Coffee", 100),
                        Electronics("Headphones", 500), GiftCard("Gift card", 100)]
    for item in cart:
        print(f"{item.name} {item.price}: tax {tax_of(item)}")
    print(f"Total tax: {total_tax(cart)}")
