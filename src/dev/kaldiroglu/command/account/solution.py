"""The pattern: each request to the bank is an object, and the teller keeps the objects.

GoF roles: `Transaction` is the Command; `Deposit`, `Withdraw`, `CloseOut` and `Transfer`
are ConcreteCommands; `Teller` is the Invoker; `domain.Account` is the Receiver. The
queue of requests for the night is in `standing_orders`.
"""

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.command.account.domain import Account, Money


@runtime_checkable
class Transaction(Protocol):
    """The Command: one request to the bank, as an object.

    GoF list "Transaction" as one of this pattern's other names (p. 233), and in a bank it
    is the obvious one. A transaction knows which account it touches and by how much, so
    `execute` takes no arguments: everything the request needs was given to it when it was
    made. That is what lets a teller hold one, put it on a list, run it tonight, or take it
    back.

    Redo is not in the protocol. To redo a transaction is to execute it again, so the
    invoker does it with the method that is already here.
    """

    def execute(self) -> None: ...

    def undo(self) -> None: ...

    @property
    def description(self) -> str:
        """One line for the journal."""
        ...


@dataclass(frozen=True)
class Deposit:
    """A ConcreteCommand: money into one account.

    It binds a receiver to an action (this account, a deposit of this much) and knows its
    own opposite. Compare the `Kind.DEPOSIT` case in `teller.Teller.undo`: that knowledge
    used to live in a `match` statement in another class.
    """

    account: Account
    amount: Money

    def execute(self) -> None:
        self.account.deposit(self.amount)

    def undo(self) -> None:
        self.account.withdraw(self.amount)

    @property
    def description(self) -> str:
        return f"deposit {self.amount} {self.account.owner}"


@dataclass(frozen=True)
class Withdraw:
    """A ConcreteCommand: money out of one account.

    If the account cannot cover it, `execute` raises and nothing has changed. So a failed
    withdrawal never reaches the teller's history, and can never be undone into money the
    account did not have.
    """

    account: Account
    amount: Money

    def execute(self) -> None:
        self.account.withdraw(self.amount)

    def undo(self) -> None:
        self.account.deposit(self.amount)

    @property
    def description(self) -> str:
        return f"withdraw {self.amount} {self.account.owner}"


@dataclass
class CloseOut:
    """A ConcreteCommand whose amount is not known until it runs: pay out the whole balance.

    The request carries no amount ("pay out whatever is there"), so undo cannot be worked
    out from the request. The command has to remember what it took. This is GoF
    implementation issue 2 (supporting undo and redo): a command may need to store "any
    original values in the receiver that can change as a result of handling the request".

    In `teller.Teller` this would be a third kind, an entry field that only one kind fills
    in, and a case in two `match` statements. Here it is one field, in the only class that
    needs it. It is the one transaction that is not frozen.
    """

    account: Account
    taken: Money = field(default=Money(), init=False)  # learned when it runs, needed to undo

    def execute(self) -> None:
        self.taken = self.account.balance
        self.account.withdraw(self.taken)

    def undo(self) -> None:
        self.account.deposit(self.taken)

    @property
    def description(self) -> str:
        return f"close out {self.account.owner}, paid {self.taken}"


@dataclass(frozen=True)
class Transfer:
    """A ConcreteCommand made of other commands: GoF's MacroCommand, with a bank's name.

    A transfer still reuses the withdrawal and the deposit. The reuse was never the mistake
    in `teller.Teller`. The mistake was that the teller recorded the two parts and forgot
    the whole. Here the whole is one object, so it goes on the history once and comes off
    it once: undo takes back both halves, in reverse order.

    It is also all or nothing on the way in. If a later step fails, the steps already taken
    are undone before the error is raised again, so a half-made transfer is never left.
    """

    source: Account
    target: Account
    amount: Money

    @property
    def steps(self) -> tuple[Transaction, ...]:
        return Withdraw(self.source, self.amount), Deposit(self.target, self.amount)

    def execute(self) -> None:
        taken: list[Transaction] = []
        try:
            for step in self.steps:
                step.execute()
                taken.append(step)
        except Exception:
            for step in reversed(taken):
                step.undo()
            raise

    def undo(self) -> None:
        for step in reversed(self.steps):
            step.undo()

    @property
    def description(self) -> str:
        return f"transfer {self.amount} {self.source.owner} -> {self.target.owner}"


class Teller:
    """The Invoker: performs transactions, keeps them, and takes them back.

    Compare `teller.Teller`. That teller had a method per operation and a `match` statement
    per direction, and it remembered names and amounts that it had to read again whenever
    it looked back. This one has no operation of its own. It is given a transaction, runs
    it, and keeps the object. So undo is "take the last one off the stack and ask it", and
    redo is "ask it again".

    Nothing in this class names an operation. Deposits, withdrawals, transfers, close-outs,
    and whatever the bank adds next are all one type to it.
    """

    def __init__(self) -> None:
        self._done: list[Transaction] = []
        self._undone: list[Transaction] = []
        self._journal: list[str] = []

    def perform(self, transaction: Transaction) -> None:
        transaction.execute()
        self._done.append(transaction)
        self._undone.clear()
        self._journal.append(transaction.description)

    def undo(self) -> None:
        if not self._done:
            return
        last = self._done.pop()
        last.undo()
        self._undone.append(last)
        self._journal.append(f"undo {last.description}")

    def redo(self) -> None:
        if not self._undone:
            return
        following = self._undone.pop()
        following.execute()
        self._done.append(following)
        self._journal.append(f"redo {following.description}")

    @property
    def can_undo(self) -> bool:
        return bool(self._done)

    @property
    def can_redo(self) -> bool:
        return bool(self._undone)

    @property
    def journal(self) -> list[str]:
        return list(self._journal)



def transfer_and_undo() -> None:
    """The transfer from the problem again; one undo takes back the whole transfer."""
    deniz = Account("Deniz", Money("1000.00"))
    emre = Account("Emre", Money("0.00"))
    teller = Teller()

    teller.perform(Transfer(deniz, emre, Money("300.00")))
    print(f"Transfer 300 from Deniz to Emre. Deniz {deniz.balance}, Emre {emre.balance}")
    teller.undo()
    print(f"Undo pressed once. Deniz {deniz.balance}, Emre {emre.balance}")
    print("Undo took back the whole transfer.")


def close_out_and_undo() -> None:
    """Close out an account, then undo: the command gives back what it took."""
    closed = Account("Deniz", Money("750.00"))
    teller = Teller()
    teller.perform(CloseOut(closed))
    print(f"Close out Deniz: balance {closed.balance}")
    teller.undo()
    print(f"Undo: balance {closed.balance} (the command remembered what it took)")
