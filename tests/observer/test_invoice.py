"""The invoice built on an `Observable` base class: the boss is added first and told second,
and nobody is told unless the "changed" flag is set first.
"""

import inspect
from decimal import Decimal

from printed import by

from dev.kaldiroglu.observer.payment import invoice as payment
from dev.kaldiroglu.observer.payment.invoice import Accountant, Boss, Invoice, Observable

UPDATE = "received an update."


def test_the_accountant_is_told_first() -> None:
    """the boss is added first, but the accountant is told first"""
    invoice = Invoice(Decimal(10_000))
    invoice.add_observer(Boss())
    invoice.add_observer(Accountant())

    lines = by(lambda: invoice.pay_balance(Decimal(5000)))

    updates = [line for line in lines if line.endswith(UPDATE)]
    assert updates == ["Accountant has received an update.", "Boss has received an update."]
    assert any(line.startswith("Invoice: Invoice [balance=5000.00, no=") for line in lines)


def test_the_run() -> None:
    """the payment run prints the accountant's update before the boss's, and only the
    accountant's after the boss is removed
    """
    lines = by(payment.two_payments)

    updates = [line for line in lines if line.endswith(UPDATE)]
    assert updates == ["Accountant has received an update.", "Boss has received an update.",
                       "Accountant has received an update."]
    assert lines.count("Some payment is made.") == 2
    assert lines[-1].startswith("Invoice: Invoice [balance=3000.00, no=")


def test_set_changed_comes_first() -> None:
    """without set_changed, notify_observers tells nobody"""
    invoice = Invoice(Decimal(100))
    invoice.add_observer(Accountant())

    assert by(invoice.notify_observers) == []

    invoice.set_changed()
    assert by(invoice.notify_observers)[1] == "Accountant has received an update."
    assert by(invoice.notify_observers) == [], "notify_observers clears the flag"


def test_observable_is_a_class() -> None:
    """Observable is a class, and it is Invoice's base"""
    assert inspect.isclass(Observable)
    assert Invoice.__bases__ == (Observable,)
    assert "notify_observers" in vars(Observable)
    assert "notify_observers" not in vars(Invoice), "the invoice inherits the subject's code"
