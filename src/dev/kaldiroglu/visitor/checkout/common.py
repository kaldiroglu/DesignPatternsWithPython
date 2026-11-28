"""What stages two and three share: the items, as the catalog team writes them, the shop's
rates and the sample cart.

The promise of the story: every item on the receipt is taxed at its own rate. Books are
taxed 5%, food 1% and electronics 20%. A gift card carries no tax and is not shipped.
"""

from dataclasses import dataclass

BOOK_TAX = 5
"""The tax on a book, in percent."""
FOOD_TAX = 1
"""The tax on food, in percent."""
ELECTRONICS_TAX = 20
"""The tax on electronics, in percent."""
STANDARD_TAX = 20
"""The tax on any other item, in percent."""

BOOK_SHIPPING = 10
FOOD_SHIPPING = 15
ELECTRONICS_SHIPPING = 25
STANDARD_SHIPPING = 10
"""The shipping cost of any other item."""


@dataclass(frozen=True)
class Item:
    """An item the shop sells, as the catalog team writes it: data only.

    Any module may add a new kind of item by writing a subclass. The catalog team adds new
    kinds when the shop starts selling them, and the checkout code is not told.
    """

    name: str
    price: int


class Book(Item):
    """A book."""


class Food(Item):
    """Food."""


class Electronics(Item):
    """Electronics."""


class GiftCard(Item):
    """Added by the catalog team after the checkout was written.

    A gift card carries no tax, because the tax is charged when it is spent. It is sent by
    e-mail, so it is not shipped.
    """


def three_items() -> list[Item]:
    """The sample cart: a book for 40, food for 100 and electronics for 500.

    Each call returns a new list, so a caller can add a gift card to it.
    """
    return [Book("Novel", 40), Food("Coffee", 100), Electronics("Headphones", 500)]
