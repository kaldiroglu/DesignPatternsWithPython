"""The types every design prices: money, customers, lines, baskets and receipts.

None of them knows about campaigns. Every design in this example has to add that knowledge
somewhere else.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_CENTS = Decimal("0.01")
_FOUR_PLACES = Decimal("0.0001")


@dataclass(frozen=True, order=True, init=False)
class Money:
    """An amount, so the examples never disagree about rounding.

    Every amount is held to two places and rounded half up, as a till does. `Money("400.00")`
    and `Money(400)` are the same amount, and `Money()` is zero. With `+`, `-`, `*` and the
    comparisons, a pricing rule reads as arithmetic on money, not arithmetic on floats.
    """

    amount: Decimal

    def __init__(self, amount: Decimal | str | int = 0) -> None:
        object.__setattr__(self, "amount",
                           Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP))

    def __add__(self, other: Money) -> Money:
        return Money(self.amount + other.amount)

    def __sub__(self, other: Money) -> Money:
        return Money(self.amount - other.amount)

    def __mul__(self, count: int) -> Money:
        return Money(self.amount * count)

    __rmul__ = __mul__

    def percent_off(self, percent: int) -> Money:
        """Takes a percentage off, so `percent_off(20)` leaves 80% of the amount."""
        kept = (Decimal(100 - percent) / 100).quantize(_FOUR_PLACES, rounding=ROUND_HALF_UP)
        return Money(self.amount * kept)

    def __str__(self) -> str:
        return format(self.amount, "f")

    def __format__(self, spec: str) -> str:
        return format(str(self), spec)


@dataclass(frozen=True)
class Customer:
    """Who is at the till, and the two facts a campaign may ask about them.

    - `name`: for the receipt
    - `is_student`: whether they showed a student card
    - `is_staff`: whether they work here
    """

    name: str
    is_student: bool = False
    is_staff: bool = False


@dataclass(frozen=True)
class Line:
    """One line on a basket: a product, its unit price, and how many of it.

    - `sku`: the name of the product on the shelf label
    - `category`: what the campaign rules group it by
    - `unit_price`: the shelf price of one, before any campaign
    - `quantity`: how many of them
    """

    sku: str
    category: str
    unit_price: Money
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity < 1:
            raise ValueError("a line needs at least one of something")

    @property
    def list_total(self) -> Money:
        """What this line costs at shelf price, before any campaign."""
        return self.unit_price * self.quantity


@dataclass(frozen=True)
class Basket:
    """What the customer is holding at the till.

    A basket knows what is in it and what that costs at shelf price. It knows nothing about
    campaigns.
    """

    customer: Customer
    lines: Sequence[Line]

    def __post_init__(self) -> None:
        object.__setattr__(self, "lines", tuple(self.lines))

    @property
    def list_total(self) -> Money:
        """The shelf price of everything in the basket, before any campaign."""
        return sum((line.list_total for line in self.lines), Money())

    @property
    def item_count(self) -> int:
        """How many items are in the basket, counting quantities."""
        return sum(line.quantity for line in self.lines)

    def in_category(self, category: str) -> list[Line]:
        """The lines in one category, cheapest first. A "buy two, get one" rule needs this."""
        return sorted((line for line in self.lines if line.category == category),
                      key=lambda line: line.unit_price)


@dataclass(frozen=True)
class Receipt:
    """What the customer is handed, and the promise the whole example depends on.

    The receipt names the campaign that was applied and states what it saved. Both need the
    same basket priced twice: once at shelf price and once under the campaign. The third
    design without the pattern cannot do that.

    - `campaign`: what to print above the total
    - `list_total`: the shelf price of the basket
    - `paid`: what the customer pays
    """

    campaign: str
    list_total: Money
    paid: Money

    @property
    def saved(self) -> Money:
        """What the campaign took off. Zero when no campaign applied."""
        return self.list_total - self.paid

    def __str__(self) -> str:
        return (f"{self.campaign:<22} list {self.list_total:>8}   "
                f"paid {self.paid:>8}   saved {self.saved:>8}")


def sample_basket() -> Basket:
    """Ceyda's basket: three books at 400 lira, and she is a student. Every stage prices it."""
    return Basket(Customer("Ceyda", is_student=True),
                  [Line("python-book", "book", Money("400.00"), 3)])
