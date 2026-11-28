"""The types every design uses: money, and an account that does banking and nothing else."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_CENTS = Decimal("0.01")


@dataclass(frozen=True, order=True, init=False)
class Money:
    """An amount of lira, always to two decimal places.

    A value, not an entity: two `Money` objects with the same amount are equal, and nothing
    changes one in place. `Money("1000.00")` and `Money(1000)` are the same amount, and
    `Money()` is zero. `+`, `-` and the comparisons answer new values.
    """

    amount: Decimal

    def __init__(self, amount: Decimal | str | int = 0) -> None:
        object.__setattr__(self, "amount",
                           Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP))

    def __add__(self, other: Money) -> Money:
        return Money(self.amount + other.amount)

    def __sub__(self, other: Money) -> Money:
        return Money(self.amount - other.amount)

    def __str__(self) -> str:
        return format(self.amount, "f")

    def __format__(self, spec: str) -> str:
        return format(str(self), spec)


class InsufficientFundsError(Exception):
    """A withdrawal larger than the balance. Nothing has changed when this is raised."""

    def __init__(self, owner: str, balance: Money, requested: Money) -> None:
        super().__init__(f"{owner} holds {balance}, which is less than {requested}")


class Account:
    """A bank account that does banking and nothing else.

    This is the class the whole example tries to protect. It has an owner, a balance and
    the two operations a balance supports. It does not know what a teller is, what undo
    means, or that anybody keeps a journal. `last_move.OneStepAccount` and
    `history.HistoryAccount` show what it looks like when it is made to know.

    In the pattern's terms this is the Receiver: the object that knows how to carry out
    the request.
    """

    def __init__(self, owner: str, opening: Money) -> None:
        self.owner = owner
        self._balance = opening

    @property
    def balance(self) -> Money:
        return self._balance

    def deposit(self, amount: Money) -> None:
        self._balance += amount

    def withdraw(self, amount: Money) -> None:
        if self._balance < amount:
            raise InsufficientFundsError(self.owner, self._balance, amount)
        self._balance -= amount

    def __repr__(self) -> str:
        return f"Account({self.owner!r}, {self._balance})"
