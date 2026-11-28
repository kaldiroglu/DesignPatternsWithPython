"""The same teller, with each request an object. Every figure the slides quote about the
pattern is counted here.
"""

import inspect
from typing import get_protocol_members

import pytest
from printed import by, code_of

from dev.kaldiroglu.command.account import solution, standing_orders
from dev.kaldiroglu.command.account.domain import Account, InsufficientFundsError, Money
from dev.kaldiroglu.command.account.solution import (
    CloseOut,
    Deposit,
    Teller,
    Transaction,
    Transfer,
    Withdraw,
)
from dev.kaldiroglu.command.account.standing_orders import StandingOrders

TRANSFER_LINES = [
    "Transfer 300 from Deniz to Emre. Deniz 700.00, Emre 300.00",
    "Undo pressed once. Deniz 1000.00, Emre 0.00",
    "Undo took back the whole transfer.",
]

CLOSE_OUT_LINES = [
    "Close out Deniz: balance 0.00",
    "Undo: balance 750.00 (the command remembered what it took)",
]

STANDING_ORDERS_LINES = [
    "Standing orders",
    "Morning: 3 orders waiting. Deniz still has 1000.00",
    "Night: Deniz 500.00, Landlord 400.00, Savings 105.00. Orders waiting: 0",
    "Night journal: [transfer 400.00 Deniz -> Landlord, transfer 100.00 Deniz -> Savings,"
    " deposit 5.00 Savings]",
    "Next morning, undo the last order: Savings 100.00",
]


def test_a_transfer_is_undone_as_one() -> None:
    """the problem with stage three, answered: one undo takes back the whole transfer"""
    deniz = Account("Deniz", Money("1000.00"))
    emre = Account("Emre", Money("0.00"))
    teller = Teller()

    teller.perform(Transfer(deniz, emre, Money("300.00")))
    assert deniz.balance == Money("700.00")
    assert emre.balance == Money("300.00")

    teller.undo()

    assert deniz.balance == Money("1000.00")
    assert emre.balance == Money("0.00")
    assert teller.journal == ["transfer 300.00 Deniz -> Emre",
                              "undo transfer 300.00 Deniz -> Emre"], \
        "one transfer, one line, one undo"


def test_undo_and_redo() -> None:
    """undo as far back as you like, and redo what you undid"""
    deniz = Account("Deniz", Money("1000.00"))
    teller = Teller()
    teller.perform(Deposit(deniz, Money("500.00")))
    teller.perform(Withdraw(deniz, Money("200.00")))

    teller.undo()
    teller.undo()
    assert deniz.balance == Money("1000.00")
    assert not teller.can_undo

    teller.redo()
    assert deniz.balance == Money("1500.00")
    assert teller.can_redo


def test_close_out_remembers_what_it_took() -> None:
    """a command remembers what it did: close out 750, undo, and 750 come back"""
    deniz = Account("Deniz", Money("750.00"))
    teller = Teller()

    teller.perform(CloseOut(deniz))
    assert deniz.balance == Money("0.00")

    teller.undo()
    assert deniz.balance == Money("750.00")
    assert teller.journal[0] == "close out Deniz, paid 750.00"


def test_a_failed_withdrawal_is_not_recorded() -> None:
    """a failed request never reaches the history, so it can never be undone into money"""
    deniz = Account("Deniz", Money("500.00"))
    teller = Teller()

    with pytest.raises(InsufficientFundsError, match="Deniz holds 500.00, which is less than 600.00"):
        teller.perform(Withdraw(deniz, Money("600.00")))
    teller.undo()

    assert deniz.balance == Money("500.00")
    assert teller.journal == []


def test_a_transfer_is_all_or_nothing() -> None:
    """a transfer that cannot be paid leaves both accounts as they were"""
    deniz = Account("Deniz", Money("100.00"))
    emre = Account("Emre", Money("0.00"))

    with pytest.raises(InsufficientFundsError):
        Teller().perform(Transfer(deniz, emre, Money("300.00")))

    assert deniz.balance == Money("100.00")
    assert emre.balance == Money("0.00")


def test_no_branch_in_the_invoker() -> None:
    """the teller names no operation: no match, no case, no isinstance"""
    # Comments and docstrings out first: the class documents what it does not do.
    code = code_of(Teller)

    assert "match " not in code
    assert "case " not in code
    assert "isinstance" not in code
    for operation in ["Deposit", "Withdraw", "Transfer", "CloseOut"]:
        assert operation not in code, f"{operation} is not named in the teller"


def test_a_new_operation_costs_one_class() -> None:
    """a new operation costs one class: a fee written in this test, undone like the rest"""
    deniz = Account("Deniz", Money("1000.00"))
    teller = Teller()

    # The whole of a new operation. It inherits from nothing: having execute, undo and a
    # description makes it a transaction.
    class MonthlyFee:
        description = "monthly fee"

        def __init__(self) -> None:
            self._charge = Withdraw(deniz, Money("25.00"))

        def execute(self) -> None:
            self._charge.execute()

        def undo(self) -> None:
            self._charge.undo()

    monthly_fee = MonthlyFee()
    assert isinstance(monthly_fee, Transaction)

    teller.perform(monthly_fee)
    assert deniz.balance == Money("975.00")

    teller.undo()
    assert deniz.balance == Money("1000.00")
    assert teller.journal[-1] == "undo monthly fee"


def test_requests_can_wait() -> None:
    """standing orders: made in the morning, run at night, undoable tomorrow"""
    deniz = Account("Deniz", Money("1000.00"))
    landlord = Account("Landlord", Money("0.00"))
    savings = Account("Savings", Money("0.00"))
    orders = StandingOrders()

    orders.schedule(Transfer(deniz, landlord, Money("400.00")))
    orders.schedule(Transfer(deniz, savings, Money("100.00")))
    orders.schedule(Deposit(savings, Money("5.00")))

    assert len(orders) == 3
    assert deniz.balance == Money("1000.00"), "nothing has happened yet"

    night_run = Teller()
    orders.run_through(night_run)

    assert len(orders) == 0
    assert deniz.balance == Money("500.00")
    assert savings.balance == Money("105.00")
    assert len(night_run.journal) == 3

    night_run.undo()
    assert savings.balance == Money("100.00"), "tonight's last order, taken back"


def test_the_request_is_complete() -> None:
    """execute takes no arguments: the request was complete when it was made"""
    assert list(inspect.signature(Transaction.execute).parameters) == ["self"]
    assert list(inspect.signature(Transaction.undo).parameters) == ["self"]
    assert get_protocol_members(Transaction) == {"execute", "undo", "description"}


def test_transfer_run_prints() -> None:
    """the transfer run: one undo takes back the whole transfer"""
    assert by(solution.transfer_and_undo) == TRANSFER_LINES


def test_close_out_run_prints() -> None:
    """the close-out run: close out 750, undo, and 750 come back"""
    assert by(solution.close_out_and_undo) == CLOSE_OUT_LINES


def test_standing_orders_run_prints() -> None:
    """the standing-orders run: three orders wait until the night run"""
    assert by(standing_orders.run_standing_orders) == STANDING_ORDERS_LINES
