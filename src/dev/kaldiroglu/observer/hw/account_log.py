"""Homework 1: the account from the Command course, as a Subject.

The account does banking and tells its listeners after each change. It does not create
transaction records; that is the listener's job. The account stays as small as it was in
the Command course's solution.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@runtime_checkable
class TransactionListener(Protocol):
    """The Observer: told about every change to an account's balance."""

    def __call__(self, account: Account, amount: int, new_balance: int, /) -> None: ...


@dataclass(frozen=True)
class Transaction:
    """One record of a change: who, how much, and the balance after it."""

    owner: str
    kind: str
    amount: int
    balance_after: int


class Account:
    """The Subject: an account that tells its listeners after each deposit or withdrawal."""

    def __init__(self, owner: str, balance: int) -> None:
        self.owner = owner
        self._balance = balance
        self._listeners: list[TransactionListener] = []

    def add_listener(self, listener: TransactionListener) -> None:
        self._listeners.append(listener)

    def deposit(self, amount: int) -> None:
        self._balance += amount
        self._notify(amount)

    def withdraw(self, amount: int) -> None:
        """Raises `ValueError`, before any listener is told, if the balance is too small."""
        if amount > self._balance:
            raise ValueError(f"{self.owner} cannot withdraw {amount}")
        self._balance -= amount
        self._notify(-amount)

    def _notify(self, amount: int) -> None:
        for listener in list(self._listeners):
            listener(self, amount, self._balance)


class TransactionLog:
    """A ConcreteObserver: creates a `Transaction` for every change it hears about.

    The homework asked that the transaction objects be created by the listener, not by the
    account. A failed withdrawal raises before any listener is told, so it is never
    recorded.
    """

    def __init__(self) -> None:
        self._transactions: list[Transaction] = []

    def __call__(self, account: Account, amount: int, new_balance: int) -> None:
        kind = "deposit" if amount >= 0 else "withdrawal"
        self._transactions.append(Transaction(account.owner, kind, abs(amount), new_balance))

    @property
    def transactions(self) -> tuple[Transaction, ...]:
        return tuple(self._transactions)


def two_changes() -> None:
    """A log listens to an account: two changes are recorded, a refused withdrawal is not."""
    account = Account("Ayse", 100)
    log = TransactionLog()
    account.add_listener(log)
    account.deposit(50)
    account.withdraw(30)
    try:
        account.withdraw(500)
    except ValueError as refused:
        print(f"Refused: {refused}")
    for transaction in log.transactions:
        print(transaction)
