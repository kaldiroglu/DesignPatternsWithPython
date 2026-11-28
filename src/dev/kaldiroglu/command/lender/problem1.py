"""Step one: the lender knows one borrower class and its method."""


class Borrower:
    """The only borrower there is. The lender names this class."""

    def borrow(self, money: int) -> None:
        print(f"Borrowing {money} and spending for family!")


class Lender:
    """Lends to a `Borrower`, and to nothing else: the hint names the concrete class."""

    def lend(self, borrower: Borrower, money: int) -> None:
        borrower.borrow(money)


def lend_once() -> None:
    """Step one: the lender lends 1000 to the one borrower class."""
    Lender().lend(Borrower(), 1000)
