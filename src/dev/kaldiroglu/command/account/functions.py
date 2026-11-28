"""The four transactions of `solution`, built from functions instead of classes.

`Transaction` has three members, `execute`, `undo` and `description`, so one function
cannot be a transaction. `FunctionTransaction` holds one function for each, and the four
module functions below build the transactions a teller performs. The `Teller` and the
`StandingOrders` are the ones from `solution` and `standing_orders`; they cannot tell the
difference.

- A deposit, a withdrawal and a transfer are easy. Each undo is the opposite operation,
  and everything it needs is known when the transaction is made, so
  `functools.partial` binds the account method to its amount.
- A close-out is not easy. It must remember how much it took, to give it back on undo.
  Its three inner functions share one variable, `taken`, through a closure, and `execute`
  rebinds it with `nonlocal`. That variable is the state a class field would hold, written
  by hand. That is why `solution.CloseOut` is a class: a request that must be undone needs
  to remember something.
- The description is a function too, because a close-out knows what it paid only after it
  has run.
"""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from dev.kaldiroglu.command.account.domain import Account, Money
from dev.kaldiroglu.command.account.solution import Teller, Transaction
from dev.kaldiroglu.command.account.standing_orders import StandingOrders


@dataclass(frozen=True)
class FunctionTransaction:
    """A transaction made of three functions: what `execute` does, what `undo` does, and the
    journal line.
    """

    on_execute: Callable[[], None]
    on_undo: Callable[[], None]
    describe: Callable[[], str]

    def execute(self) -> None:
        self.on_execute()

    def undo(self) -> None:
        self.on_undo()

    @property
    def description(self) -> str:
        return self.describe()


def deposit(account: Account, amount: Money) -> Transaction:
    """The undo of a deposit is a withdrawal of the same amount."""
    return FunctionTransaction(partial(account.deposit, amount),
                               partial(account.withdraw, amount),
                               lambda: f"deposit {amount} {account.owner}")


def withdraw(account: Account, amount: Money) -> Transaction:
    """The undo of a withdrawal puts the money back."""
    return FunctionTransaction(partial(account.withdraw, amount),
                               partial(account.deposit, amount),
                               lambda: f"withdraw {amount} {account.owner}")


def transfer(source: Account, target: Account, amount: Money) -> Transaction:
    """The withdrawal runs first. If it fails, it raises before anything has changed, so the
    transfer is still all or nothing; a deposit cannot fail.
    """

    def execute() -> None:
        source.withdraw(amount)
        target.deposit(amount)

    def undo() -> None:              # the same steps, reversed
        target.withdraw(amount)
        source.deposit(amount)

    return FunctionTransaction(execute, undo,
                               lambda: f"transfer {amount} {source.owner} -> {target.owner}")


def close_out(account: Account) -> Transaction:
    """The three functions share `taken`: the state a class would keep in a field."""
    taken = Money()

    def execute() -> None:
        nonlocal taken
        taken = account.balance
        account.withdraw(taken)

    def undo() -> None:
        account.deposit(taken)

    return FunctionTransaction(execute, undo,
                               lambda: f"close out {account.owner}, paid {taken}")


def transfer_and_undo() -> None:
    """The transfer from the problem again, made of functions; one undo takes it all back."""
    deniz = Account("Deniz", Money("1000.00"))
    emre = Account("Emre", Money("0.00"))
    teller = Teller()

    teller.perform(transfer(deniz, emre, Money("300.00")))
    print(f"Transfer 300 from Deniz to Emre. Deniz {deniz.balance}, Emre {emre.balance}")
    teller.undo()
    print(f"Undo pressed once. Deniz {deniz.balance}, Emre {emre.balance}")
    print("Undo took back the whole transfer.")


def close_out_and_undo() -> None:
    """Close out an account with functions, then undo: the closure gives back what it took."""
    closed = Account("Deniz", Money("750.00"))
    teller = Teller()
    teller.perform(close_out(closed))
    print(f"Close out Deniz: balance {closed.balance}")
    teller.undo()
    print(f"Undo: balance {closed.balance} (the command remembered what it took)")


def run_standing_orders() -> None:
    """Three orders made of functions wait in the morning, until the night run."""
    print("Standing orders")
    deniz = Account("Deniz", Money("1000.00"))
    landlord = Account("Landlord", Money("0.00"))
    savings = Account("Savings", Money("0.00"))

    orders = StandingOrders()
    orders.schedule(transfer(deniz, landlord, Money("400.00")))
    orders.schedule(transfer(deniz, savings, Money("100.00")))
    orders.schedule(deposit(savings, Money("5.00")))
    print(f"Morning: {len(orders)} orders waiting. Deniz still has {deniz.balance}")

    night_run = Teller()
    orders.run_through(night_run)
    print(f"Night: Deniz {deniz.balance}, Landlord {landlord.balance}, "
          f"Savings {savings.balance}. Orders waiting: {len(orders)}")
    print(f"Night journal: [{', '.join(night_run.journal)}]")

    night_run.undo()
    print(f"Next morning, undo the last order: Savings {savings.balance}")
