"""Homework 1: print every account of a bank to an output that is passed in.

The accounts do not print themselves. Each printer is a visitor, and it is given the
output when it is created: the console, a file, or a string buffer such as `io.StringIO`.
A new format is a new visitor; the account classes do not change.
"""

import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TextIO


@dataclass(frozen=True)
class Account(ABC):
    """The Element: an account has an owner and accepts a visitor."""

    owner: str

    @abstractmethod
    def accept(self, visitor: AccountVisitor) -> None: ...


@dataclass(frozen=True)
class CheckingAccount(Account):
    balance: int
    overdraft_limit: int

    def accept(self, visitor: AccountVisitor) -> None:
        visitor.visit_checking(self)


@dataclass(frozen=True)
class SavingsAccount(Account):
    balance: int
    interest_percent: int

    def accept(self, visitor: AccountVisitor) -> None:
        visitor.visit_savings(self)


@dataclass(frozen=True)
class LoanAccount(Account):
    debt: int
    monthly_payment: int

    def accept(self, visitor: AccountVisitor) -> None:
        visitor.visit_loan(self)


class AccountVisitor(ABC):
    """The Visitor: one method for each kind of account."""

    @abstractmethod
    def visit_checking(self, account: CheckingAccount) -> None: ...

    @abstractmethod
    def visit_savings(self, account: SavingsAccount) -> None: ...

    @abstractmethod
    def visit_loan(self, account: LoanAccount) -> None: ...


class TextPrinter(AccountVisitor):
    """A ConcreteVisitor that writes one plain line per account to the output it is given."""

    def __init__(self, out: TextIO) -> None:
        self._out = out

    def visit_checking(self, account: CheckingAccount) -> None:
        print(f"Checking {account.owner}: {account.balance}"
              f" (overdraft {account.overdraft_limit})", file=self._out)

    def visit_savings(self, account: SavingsAccount) -> None:
        print(f"Savings  {account.owner}: {account.balance}"
              f" ({account.interest_percent}% interest)", file=self._out)

    def visit_loan(self, account: LoanAccount) -> None:
        print(f"Loan     {account.owner}: owes {account.debt},"
              f" pays {account.monthly_payment} a month", file=self._out)


class HtmlPrinter(AccountVisitor):
    """A ConcreteVisitor that writes one HTML table row per account."""

    def __init__(self, out: TextIO) -> None:
        self._out = out

    def visit_checking(self, account: CheckingAccount) -> None:
        self._row("Checking", account.owner, account.balance)

    def visit_savings(self, account: SavingsAccount) -> None:
        self._row("Savings", account.owner, account.balance)

    def visit_loan(self, account: LoanAccount) -> None:
        self._row("Loan", account.owner, -account.debt)

    def _row(self, kind: str, owner: str, amount: int) -> None:
        print(f"<tr><td>{kind}</td><td>{owner}</td><td>{amount}</td></tr>", file=self._out)


def accounts() -> list[Account]:
    """Three accounts: a checking account, a savings account and a loan."""
    return [CheckingAccount("Ayse", 1200, 500), SavingsAccount("Deniz", 5000, 3),
            LoanAccount("Mert", 20000, 900)]


def text_then_html() -> None:
    """Homework 1: three accounts printed as text, then as HTML, to the console."""
    for printer in (TextPrinter(sys.stdout), HtmlPrinter(sys.stdout)):
        for account in accounts():
            account.accept(printer)
