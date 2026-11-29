"""Homework 2: a fee engine. Four adjustments on one amount, and an order question whose
answer comes from tax law.

| GoF role          | Class                                                       |
|-------------------|-------------------------------------------------------------|
| Component         | `Charge`, a protocol                                        |
| ConcreteComponent | `BasketTotal`                                               |
| Decorator         | `Adjustment`                                                |
| ConcreteDecorator | `PlatformFee`, `TransactionFee`, `ValueAddedTax`,           |
|                   | `PromotionalDiscount`, `Voucher`                            |

A discount reduces what the customer pays, and VAT is charged on what the customer pays, so
VAT goes outside the discount. With a fixed voucher the two orders differ by the VAT on the
voucher. With a percentage discount, on this basket, they agree: both adjustments multiply.
Money is `Decimal`, rounded to two places, half up, after every adjustment.
"""

from abc import ABC, abstractmethod
from decimal import ROUND_HALF_UP, Decimal
from typing import Protocol, final, runtime_checkable

_CENTS = Decimal("0.01")


def money(value: Decimal) -> Decimal:
    """`value` held to two places, rounded half up."""
    return value.quantize(_CENTS, rounding=ROUND_HALF_UP)


def _rate(percent: str) -> Decimal:
    return Decimal(percent).scaleb(-2)


@runtime_checkable
class Charge(Protocol):
    """The Component: anything that can state an amount of money."""

    @property
    def amount(self) -> Decimal: ...


class BasketTotal:
    """The ConcreteComponent: what the customer put in the basket, before any adjustment."""

    def __init__(self, amount: str) -> None:
        self._amount = money(Decimal(amount))

    @property
    def amount(self) -> Decimal:
        return self._amount


class Adjustment(ABC):
    """The Decorator: one adjustment to the amount of the charge it wraps.

    Every adjustment rounds to two places, half up, so the engine never disagrees with the
    customer's bank by a kuruş without saying why.
    """

    def __init__(self, component: Charge) -> None:
        self._component = component

    @abstractmethod
    def _adjust(self, base: Decimal) -> Decimal:
        """What this adjustment does to the amount under it."""

    @final
    @property
    def amount(self) -> Decimal:
        return money(self._adjust(self._component.amount))


class PlatformFee(Adjustment):
    """Adds the marketplace's percentage."""

    def __init__(self, component: Charge, percent: str) -> None:
        super().__init__(component)
        self._rate = _rate(percent)

    def _adjust(self, base: Decimal) -> Decimal:
        return base + base * self._rate


class TransactionFee(Adjustment):
    """Adds a flat charge for each transaction."""

    def __init__(self, component: Charge, fee: str) -> None:
        super().__init__(component)
        self._fee = Decimal(fee)

    def _adjust(self, base: Decimal) -> Decimal:
        return base + self._fee


class ValueAddedTax(Adjustment):
    """Adds VAT.

    Where it sits is not a matter of taste. VAT is charged on what the customer pays, and a
    discount reduces that, so VAT goes outside the discount. Nested the other way, the
    company charges tax on money nobody received, and a developer chose that by writing one
    line of code.
    """

    def __init__(self, component: Charge, percent: str) -> None:
        super().__init__(component)
        self._rate = _rate(percent)

    def _adjust(self, base: Decimal) -> Decimal:
        return base + base * self._rate


class PromotionalDiscount(Adjustment):
    """Takes a percentage off."""

    def __init__(self, component: Charge, percent: str) -> None:
        super().__init__(component)
        self._rate = _rate(percent)

    def _adjust(self, base: Decimal) -> Decimal:
        return base - base * self._rate


class Voucher(Adjustment):
    """Takes a fixed amount off, never below zero: a ten-lira voucher, not a percentage.

    This class makes the order question real, and the reason is arithmetic. A percentage
    discount and a percentage VAT both multiply, and on the sample basket the two orders give
    the same amount. Taking off a fixed amount and multiplying do not commute: the gap
    between the two orders is the VAT on the voucher.
    """

    def __init__(self, component: Charge, value: str) -> None:
        super().__init__(component)
        self._value = Decimal(value)

    def _adjust(self, base: Decimal) -> Decimal:
        return max(base - self._value, Decimal(0))


def subtotal() -> Charge:
    """A basket of 100.00 with an 8% platform fee and a 2.50 transaction fee."""
    return TransactionFee(PlatformFee(BasketTotal("100.00"), "8"), "2.50")


def two_kinds_of_discount() -> None:
    """A fixed voucher and a percentage discount, each with VAT inside and outside."""
    basket = BasketTotal("100.00")
    fees = subtotal()
    print(f"basket                                  {basket.amount}")
    print(f"after platform fee and transaction fee  {fees.amount}")
    print()

    # A ten-lira voucher: subtraction, which does not commute with multiplication.
    lawful = ValueAddedTax(Voucher(fees, "10.00"), "20")
    unlawful = Voucher(ValueAddedTax(fees, "20"), "10.00")
    print("VOUCHER — a fixed amount off")
    print(f"  VAT outside the voucher   (lawful)    {lawful.amount}")
    print(f"  VAT inside the voucher    (not)       {unlawful.amount}")
    print(f"  difference                            {unlawful.amount - lawful.amount}"
          "   <- the VAT on the voucher itself")
    print()

    # A percentage discount: multiplication, which does commute.
    percent_outside = ValueAddedTax(PromotionalDiscount(fees, "10"), "20")
    percent_inside = PromotionalDiscount(ValueAddedTax(fees, "20"), "10")
    print("PERCENTAGE — 10% off")
    print(f"  VAT outside the discount              {percent_outside.amount}")
    print(f"  VAT inside the discount               {percent_inside.amount}")
    print(f"  difference                            "
          f"{percent_inside.amount - percent_outside.amount}"
          "   <- none: both are multiplications")
    print()
    print("The lesson is not 'order always matters'. It is that order is a")
    print("question you must ask of each pair — and that when it does matter,")
    print("a developer choosing a line of code chose the company's tax position.")
