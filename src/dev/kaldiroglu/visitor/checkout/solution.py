"""The pattern: each item accepts a visitor, and each operation is one visitor class.

`ItemVisitor` has one method for each kind of item: `visit_book`, `visit_food`,
`visit_electronics` and `visit_gift_card`. Python has no way to give the four methods one
name, so each takes the name of its item, as in GoF's own sample code (`VisitElementA`).

Each item's `accept` calls the method for its own class: `Book.accept` calls
`visitor.visit_book(self)`. So the method that runs depends on two objects, the item and
the visitor. This is GoF implementation issue 1 (double dispatch).

The visit methods are abstract. When the catalog team adds `GiftCard`, they add
`visit_gift_card` to `ItemVisitor`, and every visitor that does not write it can no longer
be created: Python raises `TypeError`. A type checker such as mypy reports the same class
before the program runs. A missing case is an error, not a wrong total.
"""

from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass

from dev.kaldiroglu.visitor.checkout.common import (
    BOOK_SHIPPING,
    BOOK_TAX,
    ELECTRONICS_SHIPPING,
    ELECTRONICS_TAX,
    FOOD_SHIPPING,
    FOOD_TAX,
)


@dataclass(frozen=True)
class Item(ABC):
    """The Element: an item holds its data, accepts a visitor and calls it back."""

    name: str
    price: int

    @abstractmethod
    def accept[R](self, visitor: ItemVisitor[R]) -> R:
        """Calls the visitor's method for this item's class, and returns what it returns."""


class Book(Item):
    """A ConcreteElement: data, and one line that calls the visitor back."""

    def accept[R](self, visitor: ItemVisitor[R]) -> R:
        return visitor.visit_book(self)


class Food(Item):
    """A ConcreteElement: data, and one line that calls the visitor back."""

    def accept[R](self, visitor: ItemVisitor[R]) -> R:
        return visitor.visit_food(self)


class Electronics(Item):
    """A ConcreteElement: data, and one line that calls the visitor back."""

    def accept[R](self, visitor: ItemVisitor[R]) -> R:
        return visitor.visit_electronics(self)


class GiftCard(Item):
    """A ConcreteElement: data, and one line that calls the visitor back."""

    def accept[R](self, visitor: ItemVisitor[R]) -> R:
        return visitor.visit_gift_card(self)


class ItemVisitor[R](ABC):
    """The Visitor: one abstract method for each kind of item.

    `R` is what the operation returns for one item: a number for the tax, text for a
    receipt line.
    """

    @abstractmethod
    def visit_book(self, book: Book) -> R: ...

    @abstractmethod
    def visit_food(self, food: Food) -> R: ...

    @abstractmethod
    def visit_electronics(self, electronics: Electronics) -> R: ...

    @abstractmethod
    def visit_gift_card(self, gift_card: GiftCard) -> R: ...


class TaxVisitor(ItemVisitor[int]):
    """A ConcreteVisitor: the whole tax rule, in one class."""

    def visit_book(self, book: Book) -> int:
        return book.price * BOOK_TAX // 100

    def visit_food(self, food: Food) -> int:
        return food.price * FOOD_TAX // 100

    def visit_electronics(self, electronics: Electronics) -> int:
        return electronics.price * ELECTRONICS_TAX // 100

    def visit_gift_card(self, gift_card: GiftCard) -> int:
        return 0                        # taxed when it is spent


class ShippingVisitor(ItemVisitor[int]):
    """A ConcreteVisitor: the whole shipping rule, in one class."""

    def visit_book(self, book: Book) -> int:
        return BOOK_SHIPPING

    def visit_food(self, food: Food) -> int:
        return FOOD_SHIPPING

    def visit_electronics(self, electronics: Electronics) -> int:
        return ELECTRONICS_SHIPPING

    def visit_gift_card(self, gift_card: GiftCard) -> int:
        return 0                        # sent by e-mail


class ReceiptLineVisitor(ItemVisitor[str]):
    """A ConcreteVisitor that returns text: the line printed on the receipt."""

    def visit_book(self, book: Book) -> str:
        return f"Book        {book.name} {book.price}"

    def visit_food(self, food: Food) -> str:
        return f"Food        {food.name} {food.price}"

    def visit_electronics(self, electronics: Electronics) -> str:
        return f"Electronics {electronics.name} {electronics.price}"

    def visit_gift_card(self, gift_card: GiftCard) -> str:
        return f"Gift card   {gift_card.name} {gift_card.price} (sent by e-mail)"


class Checkout:
    """The ObjectStructure: the cart. It walks its items and sends each one the visitor."""

    def __init__(self, cart: Iterable[Item]) -> None:
        self._cart = tuple(cart)

    def total(self, visitor: ItemVisitor[int]) -> int:
        """The sum of what the visitor returns for each item."""
        return sum(item.accept(visitor) for item in self._cart)

    def lines(self, visitor: ItemVisitor[str]) -> list[str]:
        """What the visitor returns for each item, in the order of the cart."""
        return [item.accept(visitor) for item in self._cart]


def visitors() -> None:
    """The pattern: the tax, the shipping and the receipt of a cart with a gift card."""
    checkout = Checkout([Book("Novel", 40), Food("Coffee", 100),
                         Electronics("Headphones", 500), GiftCard("Gift card", 100)])
    print(f"Visitors: tax {checkout.total(TaxVisitor())},"
          f" shipping {checkout.total(ShippingVisitor())}")
    print("Receipt")
    for line in checkout.lines(ReceiptLineVisitor()):
        print(f"  {line}")
