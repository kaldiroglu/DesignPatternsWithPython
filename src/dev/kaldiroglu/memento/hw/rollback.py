"""Homework 2: roll back a batch of transfers when one of them fails.

`Batch` takes a memento of every account before the first transfer. If any transfer fails,
it gives every account its memento back, so no half-done batch remains. The batch does not
need to know how to reverse a transfer.
"""

from collections.abc import Iterable
from dataclasses import dataclass


class Account:
    """The Originator: an account that cannot go below zero."""

    @dataclass(frozen=True, slots=True, repr=False, eq=False)
    class Saved:
        """The Memento: the balance at one moment, in an underscore attribute."""

        _balance: int

    def __init__(self, owner: str, balance: int) -> None:
        self._owner = owner
        self._balance = balance

    def withdraw(self, amount: int) -> None:
        if amount > self._balance:
            raise ValueError(f"{self._owner} cannot pay {amount}")
        self._balance -= amount

    def deposit(self, amount: int) -> None:
        self._balance += amount

    def save(self) -> Account.Saved:
        return Account.Saved(self._balance)

    def restore(self, saved: Account.Saved) -> None:
        self._balance = saved._balance

    def __str__(self) -> str:
        return f"{self._owner} {self._balance}"


@dataclass(frozen=True)
class Transfer:
    """One transfer: from one account to another."""

    source: Account
    target: Account
    amount: int


class Batch:
    """The Caretaker: runs a list of transfers as one unit, and rolls back when one fails."""

    def __init__(self) -> None:
        self._transfers: list[Transfer] = []

    def add(self, source: Account, target: Account, amount: int) -> None:
        self._transfers.append(Transfer(source, target, amount))

    def run(self, accounts: Iterable[Account]) -> str:
        """Returns "done", or why the batch was rolled back."""
        before = [(account, account.save()) for account in accounts]
        try:
            for transfer in self._transfers:
                transfer.source.withdraw(transfer.amount)
                transfer.target.deposit(transfer.amount)
        except ValueError as error:
            for account, saved in before:
                account.restore(saved)
            return f"rolled back: {error}"
        return "done"


def two_batches() -> None:
    """Two batches to Can: the first fails at Ayse's transfer and is rolled back."""
    ali = Account("Ali", 100)
    ayse = Account("Ayse", 50)
    can = Account("Can", 0)
    accounts = (ali, ayse, can)

    failing = Batch()
    failing.add(ali, can, 80)
    failing.add(ayse, can, 70)
    print(f"Batch 1: {failing.run(accounts)} -> {ali}, {ayse}, {can}")

    working = Batch()
    working.add(ali, can, 80)
    working.add(ayse, can, 50)
    print(f"Batch 2: {working.run(accounts)} -> {ali}, {ayse}, {can}")
