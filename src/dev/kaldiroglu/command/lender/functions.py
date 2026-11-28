"""The lender of `pattern`, with the command as a plain function.

`pattern.Command` has one method, `execute(money)`, so it is a function from an amount to
nothing: `Callable[[int], None]`. The lender takes one, and a lambda, a function or a bound
method can be the borrower or the tax office. No `Command` protocol and no command classes
are needed. This is the form most Python code uses for a command with no undo.
"""

from collections.abc import Callable


class Lender:
    """Lends to any function that takes an amount."""

    def lend(self, command: Callable[[int], None], money: int) -> None:
        command(money)


def lend_to_functions() -> None:
    """The loans of the pattern step, with two functions; the tax office also prints the amount."""

    def borrower(money: int) -> None:
        print(f"Borrowing {money} and spending for family!")

    def tax_office(money: int) -> None:
        print(f"Receiving for the tax payment: {money}")

    lender = Lender()
    lender.lend(borrower, 1000)
    lender.lend(tax_office, 2000)
