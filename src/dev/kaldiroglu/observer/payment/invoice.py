"""An invoice that tells the boss and the accountant when a payment is made.

The subject here is `Observable`, a base class that the observed class must inherit. It
keeps the observers and a "changed" flag. `notify_observers` does nothing unless
`set_changed` was called first, and it clears the flag, so every change needs two calls:
`set_changed()`, then `notify_observers()`. A class that forgets the first call tells
nobody. `Observable` tells the observers in the reverse of the order they were added: the
boss is added first, but the accountant is told first.

Because `Observable` is a class, `Invoice` gets its observers by inheritance. The example
shows what that costs: the subject's code lives in the invoice's base class, and the order
in which the observers are told is a rule of that base class, not of the invoice.
"""

from decimal import ROUND_HALF_UP, Decimal
from itertools import count
from typing import Protocol, runtime_checkable

CENT = Decimal("0.01")


@runtime_checkable
class Observer(Protocol):
    """The Observer: told which object changed, and given an optional argument."""

    def update(self, observable: Observable, arg: object) -> None: ...


class Observable:
    """The Subject: a base class with a list of observers and a "changed" flag."""

    def __init__(self) -> None:
        self._observers: list[Observer] = []
        self._changed = False

    def add_observer(self, observer: Observer) -> None:
        self._observers.append(observer)

    def delete_observer(self, observer: Observer) -> None:
        self._observers.remove(observer)

    def set_changed(self) -> None:
        """Sets the "changed" flag, so the next `notify_observers` tells the observers."""
        self._changed = True

    def notify_observers(self, arg: object = None) -> None:
        """Tells every observer, the last one added first, if the "changed" flag is
        set. Then it clears the flag.
        """
        if not self._changed:
            return
        self._changed = False
        for observer in reversed(self._observers):
            observer.update(self, arg)


class Invoice(Observable):
    """The ConcreteSubject: an invoice with a balance, numbered 1, 2, 3 in the order made.

    The balance is a `Decimal` held to two places, rounded half up.
    """

    _numbers = count(1)

    def __init__(self, balance: Decimal) -> None:
        super().__init__()
        self.no = next(Invoice._numbers)
        self.balance = balance.quantize(CENT, ROUND_HALF_UP)

    def pay_balance(self, amount: Decimal) -> None:
        print("Some payment is made.")
        self.balance = (self.balance - amount).quantize(CENT, ROUND_HALF_UP)
        self.set_changed()
        self.notify_observers()

    def __str__(self) -> str:
        return f"Invoice [balance={self.balance}, no={self.no}]"


class Accountant:
    """A ConcreteObserver: prints the invoice it was told about."""

    def update(self, observable: Observable, arg: object) -> None:
        print("\nAccountant has received an update.")
        print(f"Invoice: {observable}")


class Boss:
    """A ConcreteObserver: prints the invoice it was told about, without a label."""

    def update(self, observable: Observable, arg: object) -> None:
        print("\nBoss has received an update.")
        print(observable)


def two_payments() -> None:
    """Two payments: both observers are told of the first, and only the accountant of the second."""
    invoice = Invoice(Decimal(10_000))
    boss, accountant = Boss(), Accountant()
    invoice.add_observer(boss)
    invoice.add_observer(accountant)
    invoice.pay_balance(Decimal(5000))
    invoice.delete_observer(boss)
    invoice.pay_balance(Decimal(2000))
