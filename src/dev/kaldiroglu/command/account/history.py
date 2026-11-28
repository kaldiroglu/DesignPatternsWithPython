"""Stage two: the account keeps a history, so both steps can be undone.

`Kind` is here because stage two is where an operation is first remembered by its name.
Stage three, in `teller`, uses the same enum.
"""

from dataclasses import dataclass
from enum import StrEnum, auto

from dev.kaldiroglu.command.account.domain import InsufficientFundsError, Money


class Kind(StrEnum):
    """The operations a teller can perform, as names.

    Stages two and three remember an operation by writing down its name and its amount,
    and then branch on the name to reverse it. Every member here is a case in two `match`
    statements. As a `StrEnum`, a member is its own lowercase name: `Kind.DEPOSIT` is
    `"deposit"`.
    """

    DEPOSIT = auto()
    WITHDRAW = auto()


@dataclass(frozen=True)
class _Entry:
    kind: Kind
    amount: Money

    def __str__(self) -> str:
        return f"{self.kind} {self.amount}"


class HistoryAccount:
    """Stage two: the account keeps a history.

    A real improvement on stage one. The account keeps every operation it has performed,
    so a teller can undo as far back as they like, redo what they undid, and give the
    auditors a journal of the day. Nothing is lost, and the names are an enum, so a typo is
    an `AttributeError` at the line that has it, not a branch that never runs.

    What it costs is the account. It now has eight public members and three of them are
    banking. The other five are helpers around them: undo, redo, the journal, and the two
    questions a screen asks before it enables a button. And every operation lives in three
    places: the method that performs it, a case in `undo` and a case in `redo`. A third
    operation is an edit to all three.
    """

    def __init__(self, owner: str, opening: Money) -> None:
        self._owner = owner
        self._balance = opening
        self._done: list[_Entry] = []
        self._undone: list[_Entry] = []
        self._journal: list[str] = []

    @property
    def balance(self) -> Money:
        return self._balance

    def deposit(self, amount: Money) -> None:
        self._balance += amount
        self._record(_Entry(Kind.DEPOSIT, amount))

    def withdraw(self, amount: Money) -> None:
        if self._balance < amount:
            raise InsufficientFundsError(self._owner, self._balance, amount)
        self._balance -= amount
        self._record(_Entry(Kind.WITHDRAW, amount))

    def undo(self) -> None:
        if not self._done:
            return
        last = self._done.pop()
        match last.kind:
            case Kind.DEPOSIT:
                self._balance -= last.amount
            case Kind.WITHDRAW:
                self._balance += last.amount
        self._undone.append(last)
        self._journal.append(f"undo {last}")

    def redo(self) -> None:
        if not self._undone:
            return
        following = self._undone.pop()
        match following.kind:
            case Kind.DEPOSIT:
                self._balance += following.amount
            case Kind.WITHDRAW:
                self._balance -= following.amount
        self._done.append(following)
        self._journal.append(f"redo {following}")

    @property
    def can_undo(self) -> bool:
        return bool(self._done)

    @property
    def can_redo(self) -> bool:
        return bool(self._undone)

    @property
    def journal(self) -> list[str]:
        return list(self._journal)

    def _record(self, entry: _Entry) -> None:
        self._done.append(entry)
        self._undone.clear()
        self._journal.append(str(entry))


def stage_two() -> None:
    """Stage two: the same steps; both are undone, and the journal shows them."""
    two = HistoryAccount("Deniz", Money("1000.00"))
    two.deposit(Money("500.00"))
    two.withdraw(Money("200.00"))
    two.undo()
    two.undo()
    print(f"Stage two: the same steps. Balance: {two.balance}")
    print(f"Stage two journal: [{', '.join(two.journal)}]")
