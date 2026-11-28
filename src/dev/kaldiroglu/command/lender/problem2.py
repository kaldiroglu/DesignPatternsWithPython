"""Step two: the lender knows a borrower protocol, so any borrower fits.

This is the Strategy shape. The object is hidden behind `Borrower`, and the method is not:
whatever is passed in still has to borrow.
"""

from typing import Protocol, runtime_checkable


@runtime_checkable
class Borrower(Protocol):
    """Anything with a `borrow` method. A borrower does not inherit from it."""

    def borrow(self, money: int) -> None: ...


class ConcreteBorrower1:
    def borrow(self, money: int) -> None:
        print(f"Borrowing {money} and spending for family!")


class ConcreteBorrower2:
    def borrow(self, money: int) -> None:
        print(f"Borrowing {money} and spending for school!")


class Lender:
    """Lends to any `Borrower`, and still calls `borrow`."""

    def lend(self, borrower: Borrower, money: int) -> None:
        borrower.borrow(money)


def lend_twice() -> None:
    """Step two: the lender lends to two borrowers through the protocol."""
    lender = Lender()
    lender.lend(ConcreteBorrower1(), 1000)
    lender.lend(ConcreteBorrower2(), 2000)
