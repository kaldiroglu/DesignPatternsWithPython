"""Stage three: the history moves out of the account and into the teller."""

from dataclasses import dataclass

from dev.kaldiroglu.command.account.domain import Account, Money
from dev.kaldiroglu.command.account.history import Kind


@dataclass(frozen=True)
class _Entry:
    kind: Kind
    account: Account
    amount: Money

    def __str__(self) -> str:
        return f"{self.kind} {self.amount} {self.account.owner}"


class Teller:
    """Stage three: the history moves out of the account.

    The best of the three, and where a careful team arrives. The account is back to doing
    banking and nothing else: `domain.Account` does not know it can be undone. The teller
    performs each operation, writes down what it did, and branches on what it wrote down to
    reverse it. Undo, redo and the journal all work, across any number of accounts.

    Then the bank adds transfers. A transfer is a withdrawal and a deposit, both already
    written and both already undoable, so `transfer` reuses them. That is what a good
    developer should do. It records two entries. The teller presses Undo once, and Undo
    takes back the deposit and leaves the withdrawal: the money has left one account and
    arrived nowhere.

    The fix inside this design is a third `Kind`, an entry field that only transfers use,
    and a case in both `match` statements. The request was never a thing the teller could
    hold. It was a name and an amount that the teller has to read again every time it
    looks back.
    """

    def __init__(self) -> None:
        self._done: list[_Entry] = []
        self._undone: list[_Entry] = []
        self._journal: list[str] = []

    def deposit(self, account: Account, amount: Money) -> None:
        account.deposit(amount)
        self._record(_Entry(Kind.DEPOSIT, account, amount))

    def withdraw(self, account: Account, amount: Money) -> None:
        account.withdraw(amount)
        self._record(_Entry(Kind.WITHDRAW, account, amount))

    def transfer(self, source: Account, target: Account, amount: Money) -> None:
        """Added later, by reusing the two operations that already work."""
        self.withdraw(source, amount)
        self.deposit(target, amount)

    def undo(self) -> None:
        if not self._done:
            return
        last = self._done.pop()
        match last.kind:
            case Kind.DEPOSIT:
                last.account.withdraw(last.amount)
            case Kind.WITHDRAW:
                last.account.deposit(last.amount)
        self._undone.append(last)
        self._journal.append(f"undo {last}")

    def redo(self) -> None:
        if not self._undone:
            return
        following = self._undone.pop()
        match following.kind:
            case Kind.DEPOSIT:
                following.account.deposit(following.amount)
            case Kind.WITHDRAW:
                following.account.withdraw(following.amount)
        self._done.append(following)
        self._journal.append(f"redo {following}")

    @property
    def journal(self) -> list[str]:
        return list(self._journal)

    def _record(self, entry: _Entry) -> None:
        self._done.append(entry)
        self._undone.clear()
        self._journal.append(str(entry))


def transfer_undo() -> None:
    """Stage three: the teller transfers 300, and one undo takes back only half of it."""
    deniz = Account("Deniz", Money("1000.00"))
    emre = Account("Emre", Money("0.00"))
    teller = Teller()
    teller.transfer(deniz, emre, Money("300.00"))
    print(f"Stage three: transfer 300 from Deniz to Emre. Deniz {deniz.balance}, "
          f"Emre {emre.balance}")
    teller.undo()
    print(f"Undo pressed once. Deniz {deniz.balance}, Emre {emre.balance}")
    lost = Money("1000.00") - (deniz.balance + emre.balance)
    print(f"Undo took back only the deposit. {lost} lira left Deniz and arrived nowhere.")
    print(f"Journal: [{', '.join(teller.journal)}]")
