"""Step three: the lender runs any command, and does not know what it does with the money.

The amount arrives when `execute` is called, not when the command is made. So this command
cannot be queued or undone without storing the amount somewhere else. Compare
`account.solution.Transaction`, whose `execute` takes nothing.
"""

from typing import Protocol, runtime_checkable


@runtime_checkable
class Command(Protocol):
    """The Command: one method, and its name says nothing about borrowing."""

    def execute(self, money: int) -> None: ...


class Borrower:
    """A ConcreteCommand that borrows the money."""

    def execute(self, money: int) -> None:
        print(f"Borrowing {money} and spending for family!")


class TaxOffice:
    """A ConcreteCommand that takes the money for a tax debt. Nothing is borrowed, and the
    lender cannot tell.
    """

    def execute(self, money: int) -> None:
        print("Receiving for the tax payment!")


class Lender:
    """The Invoker: it knows a `Command` and its `execute` method, and nothing else."""

    def lend(self, command: Command, money: int) -> None:
        command.execute(money)


def lend_to_commands() -> None:
    """Step three: the lender runs a borrower and a tax office, both commands."""
    lender = Lender()
    command: Command = Borrower()
    lender.lend(command, 1000)

    command = TaxOffice()
    lender.lend(command, 2000)
