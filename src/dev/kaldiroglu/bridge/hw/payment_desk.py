"""Homework 2, the payment desk: payment kinds over a bank, a wallet and a cash drawer.

A bank gateway and a wallet authorize first and capture later. Cash does neither: the
money is in the drawer or it is not. There are three answers, and this module takes the
third:

1. Add `supports_two_phase()` to the provider and let the payment branch on it. Rejected:
   that `bool` asks "which implementation are you?", and every branch on it is a piece of
   the payment that knows about providers.
2. Split the provider into two protocols and let the payment find out which one it holds.
   Rejected for the same reason, with a type instead of a `bool`.
3. Keep the two steps, and let cash do both in the first. `CashDrawer.authorize` returns an
   authorization that is already settled, and its `capture` only returns the receipt.

The cost: an authorization from the cash drawer cannot be voided, because the money has
already moved. So there is no `void` operation: only two of the three providers could
offer it.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import ROUND_DOWN, Decimal
from typing import Protocol, runtime_checkable

CENT = Decimal("0.01")


@dataclass(frozen=True)
class Authorization:
    """A hold on money that has not moved yet. `settled` is true when it has already moved,
    so that capture has nothing left to do."""

    reference: str
    amount: Decimal
    settled: bool


@dataclass(frozen=True)
class Receipt:
    """Proof that money moved."""

    reference: str
    amount: Decimal
    provider: str


@runtime_checkable
class PaymentProvider(Protocol):
    """The Implementor: the primitive operations every way of taking money supports."""

    @property
    def name(self) -> str: ...

    def authorize(self, amount: Decimal) -> Authorization: ...

    def capture(self, authorization: Authorization) -> Receipt: ...

    def refund(self, amount: Decimal, reference: str) -> Receipt: ...


class BankGateway:
    """A ConcreteImplementor: a card gateway, which really has two steps."""

    name = "bank"

    def __init__(self) -> None:
        self._counter = 0

    def authorize(self, amount: Decimal) -> Authorization:
        self._counter += 1
        return Authorization(f"BANK-{self._counter}", amount, False)

    def capture(self, authorization: Authorization) -> Receipt:
        return Receipt(authorization.reference, authorization.amount, self.name)

    def refund(self, amount: Decimal, reference: str) -> Receipt:
        return Receipt(f"{reference}-R", -amount, self.name)


class Wallet:
    """A ConcreteImplementor: a stored-value wallet. It also has two steps."""

    name = "wallet"

    def __init__(self) -> None:
        self._counter = 0

    def authorize(self, amount: Decimal) -> Authorization:
        self._counter += 1
        return Authorization(f"WLT-{self._counter}", amount, False)

    def capture(self, authorization: Authorization) -> Receipt:
        return Receipt(authorization.reference, authorization.amount, self.name)

    def refund(self, amount: Decimal, reference: str) -> Receipt:
        return Receipt(f"{reference}-R", -amount, self.name)


class CashDrawer:
    """A ConcreteImplementor: notes and coins, at the desk.

    There is no hold and no later settlement. `authorize` takes the money and says so with
    an authorization that is already settled, so `capture` has nothing to do. The payment
    calls both, in order, as it does for the bank, and never learns that one did nothing.
    """

    name = "cash"

    def __init__(self) -> None:
        self._counter = 0

    def authorize(self, amount: Decimal) -> Authorization:
        self._counter += 1
        return Authorization(f"CASH-{self._counter}", amount, True)

    def capture(self, authorization: Authorization) -> Receipt:
        return Receipt(authorization.reference, authorization.amount, self.name)

    def refund(self, amount: Decimal, reference: str) -> Receipt:
        return Receipt(f"{reference}-R", -amount, self.name)


class Payment(ABC):
    """The Abstraction: a kind of payment, over the provider it was given. Nothing below
    names a bank, a wallet or a drawer."""

    def __init__(self, provider: PaymentProvider) -> None:
        self.provider = provider

    @abstractmethod
    def collect(self, amount: Decimal) -> list[Receipt]:
        """Takes the money, in this kind of payment's way."""


class OneOffPayment(Payment):
    """A RefinedAbstraction: authorize, then capture, once."""

    def collect(self, amount: Decimal) -> list[Receipt]:
        return [self.provider.capture(self.provider.authorize(amount))]


class InstallmentPlan(Payment):
    """A RefinedAbstraction: the same amount, taken in equal parts.

    The rounding rule (every part equal, the rest added to the first) is written once, and
    is right on every provider, the cash drawer included.
    """

    def __init__(self, provider: PaymentProvider, installments: int) -> None:
        if installments < 2:
            raise ValueError("an installment plan needs at least two")
        super().__init__(provider)
        self.installments = installments

    def collect(self, amount: Decimal) -> list[Receipt]:
        each = (amount / self.installments).quantize(CENT, rounding=ROUND_DOWN)
        remainder = amount - each * self.installments
        dues = [each + remainder] + [each] * (self.installments - 1)
        return [self.provider.capture(self.provider.authorize(due)) for due in dues]


class Refund(Payment):
    """A RefinedAbstraction: money going the other way."""

    def __init__(self, provider: PaymentProvider, original_reference: str) -> None:
        super().__init__(provider)
        self.original_reference = original_reference

    def collect(self, amount: Decimal) -> list[Receipt]:
        return [self.provider.refund(amount, self.original_reference)]


def one_rule_three_providers() -> None:
    """The same InstallmentPlan code over a bank, a wallet and a cash drawer."""
    amount = Decimal("1000.00")
    providers: list[PaymentProvider] = [BankGateway(), Wallet(), CashDrawer()]

    print(f"A one-off payment of {amount}:")
    for provider in providers:
        print(f"  {OneOffPayment(provider).collect(amount)}")

    print("\nThe same 1000.00 in three installments — one rounding rule, three providers:")
    for provider in providers:
        amounts = [receipt.amount for receipt in InstallmentPlan(provider, 3).collect(amount)]
        print(f"  {provider.name:<7} [{', '.join(map(str, amounts))}]  "
              f"sum {sum(amounts, Decimal(0))}")

    print("\nCash never authorized anything — its authorize() took the money and")
    print("its capture() did nothing. InstallmentPlan cannot tell, and must not.")
