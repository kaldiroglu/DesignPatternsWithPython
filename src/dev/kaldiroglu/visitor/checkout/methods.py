"""Stage one: every operation is a property of the item.

Each item class knows its own tax, its own shipping cost and its own receipt line. It
works, and it is fast to write. What it costs:

- The tax rules are in three classes, and so are the shipping rules.
- The next operation, such as customs codes or loyalty points, is an edit to every item
  class.
- The item classes belong to the catalog team, and the operations belong to the checkout.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Item(ABC):
    """Stage one's item: data, and every operation the checkout needs.

    The three operations are abstract, so an item class that leaves one out cannot be
    created: Python raises `TypeError`.
    """

    name: str
    price: int

    @property
    @abstractmethod
    def tax(self) -> int:
        """The tax on this item."""

    @property
    @abstractmethod
    def shipping_cost(self) -> int:
        """What it costs to ship this item."""

    @property
    @abstractmethod
    def receipt_line(self) -> str:
        """The line printed on the receipt."""


class Book(Item):
    """A book computes its own tax, shipping cost and receipt line."""

    @property
    def tax(self) -> int:
        return self.price * 5 // 100

    @property
    def shipping_cost(self) -> int:
        return 10

    @property
    def receipt_line(self) -> str:
        return f"{self.name} {self.price} (tax {self.tax})"


class Food(Item):
    """Food computes its own tax, shipping cost and receipt line."""

    @property
    def tax(self) -> int:
        return self.price // 100

    @property
    def shipping_cost(self) -> int:
        return 15

    @property
    def receipt_line(self) -> str:
        return f"{self.name} {self.price} (tax {self.tax})"


class Electronics(Item):
    """Electronics computes its own tax, shipping cost and receipt line."""

    @property
    def tax(self) -> int:
        return self.price * 20 // 100

    @property
    def shipping_cost(self) -> int:
        return 25

    @property
    def receipt_line(self) -> str:
        return f"{self.name} {self.price} (tax {self.tax})"


def stage_one() -> None:
    """Stage one: each item computes its own tax, shipping cost and receipt line."""
    cart: list[Item] = [Book("Novel", 40), Food("Coffee", 100),
                        Electronics("Headphones", 500)]
    for item in cart:
        print(item.receipt_line)
    tax = sum(item.tax for item in cart)
    shipping = sum(item.shipping_cost for item in cart)
    print(f"Tax {tax}, shipping {shipping}")
    print("Three operations, written in each of the three item classes.")
