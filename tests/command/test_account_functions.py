"""The account's transactions built from functions, against the classes of `solution`."""

import pytest
from printed import by

from dev.kaldiroglu.command.account import functions, solution, standing_orders
from dev.kaldiroglu.command.account.domain import Account, InsufficientFundsError, Money
from dev.kaldiroglu.command.account.functions import close_out, deposit, transfer, withdraw
from dev.kaldiroglu.command.account.solution import (
    CloseOut,
    Deposit,
    Teller,
    Transaction,
    Transfer,
    Withdraw,
)


def test_transfer_prints_the_same_as_the_classes() -> None:
    """the transfer run prints the same lines as the version with transaction classes"""
    assert by(functions.transfer_and_undo) == by(solution.transfer_and_undo)


def test_close_out_prints_the_same_as_the_classes() -> None:
    """the close-out run prints the same lines as the version with transaction classes"""
    assert by(functions.close_out_and_undo) == by(solution.close_out_and_undo)


def test_standing_orders_print_the_same_as_the_classes() -> None:
    """the standing-orders run prints the same lines as the version with transaction classes"""
    assert by(functions.run_standing_orders) == by(standing_orders.run_standing_orders)


def test_same_descriptions() -> None:
    """each transaction made of functions writes the same journal line as its class"""
    deniz = Account("Deniz", Money("1000.00"))
    emre = Account("Emre", Money("0.00"))

    assert deposit(deniz, Money("5.00")).description == Deposit(deniz, Money("5.00")).description
    assert withdraw(deniz, Money("5.00")).description == Withdraw(deniz, Money("5.00")).description
    assert (transfer(deniz, emre, Money("300.00")).description
            == Transfer(deniz, emre, Money("300.00")).description)
    assert close_out(deniz).description == CloseOut(deniz).description
    assert isinstance(close_out(deniz), Transaction)


def test_close_out_remembers() -> None:
    """a close-out remembers what it took, in a variable its functions share"""
    deniz = Account("Deniz", Money("750.00"))
    teller = Teller()
    teller.perform(close_out(deniz))
    assert deniz.balance == Money("0.00")
    assert teller.journal[-1] == "close out Deniz, paid 750.00"
    teller.undo()
    assert deniz.balance == Money("750.00")


def test_a_transfer_is_all_or_nothing() -> None:
    """a transfer that cannot be paid changes nothing and is not recorded"""
    deniz = Account("Deniz", Money("100.00"))
    emre = Account("Emre", Money("0.00"))
    teller = Teller()
    with pytest.raises(InsufficientFundsError):
        teller.perform(transfer(deniz, emre, Money("300.00")))
    assert deniz.balance == Money("100.00")
    assert emre.balance == Money("0.00")
    assert teller.journal == []


def test_undo_and_redo() -> None:
    """undo and redo work on transactions made of functions as on classes"""
    deniz = Account("Deniz", Money("1000.00"))
    teller = Teller()
    teller.perform(deposit(deniz, Money("500.00")))
    teller.perform(withdraw(deniz, Money("200.00")))
    teller.undo()
    teller.undo()
    assert deniz.balance == Money("1000.00")
    teller.redo()
    assert deniz.balance == Money("1500.00")
