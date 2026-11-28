"""Stage one: the account remembers its last move, so a second undo does nothing."""

from dev.kaldiroglu.command.account.domain import InsufficientFundsError, Money


class OneStepAccount:
    """Stage one: the account remembers its last move.

    The teller screen gets an Undo button, and the quickest place to put undo is on the
    account itself. So the account writes down what it last did and how much, and `undo`
    branches on that to do the opposite.

    It works, and for a single slip it is all a teller needs. What it costs:

    - One step only. A second undo finds nothing to reverse, because the account remembers
      one operation and the first undo erased it.
    - Two of the account's four attributes are not about money. They are bookkeeping for a
      screen the account should never have heard of.
    - Every new operation is an edit to `undo` as well as a new method.
    """

    def __init__(self, owner: str, opening: Money) -> None:
        self.owner = owner
        self._balance = opening
        self._last_kind = "NONE"      # what the last operation was
        self._last_amount = Money()   # and how much it moved

    @property
    def balance(self) -> Money:
        return self._balance

    def deposit(self, amount: Money) -> None:
        self._balance += amount
        self._last_kind = "DEPOSIT"
        self._last_amount = amount

    def withdraw(self, amount: Money) -> None:
        if self._balance < amount:
            raise InsufficientFundsError(self.owner, self._balance, amount)
        self._balance -= amount
        self._last_kind = "WITHDRAW"
        self._last_amount = amount

    def undo(self) -> None:
        match self._last_kind:
            case "DEPOSIT":
                self._balance -= self._last_amount
            case "WITHDRAW":
                self._balance += self._last_amount
            case _:
                pass                  # nothing to undo
        self._last_kind = "NONE"


def stage_one() -> None:
    """Stage one: deposit, withdraw and undo twice; the second undo does nothing."""
    one = OneStepAccount("Deniz", Money("1000.00"))
    one.deposit(Money("500.00"))
    one.withdraw(Money("200.00"))
    one.undo()
    one.undo()
    print(f"Stage one: deposit 500, withdraw 200, undo twice. Balance: {one.balance} "
          "(the second undo did nothing)")
