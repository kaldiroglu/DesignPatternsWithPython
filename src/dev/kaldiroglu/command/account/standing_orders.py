"""Queue requests: transactions made in the morning and carried out at night."""

from collections import deque

from dev.kaldiroglu.command.account.domain import Account, Money
from dev.kaldiroglu.command.account.solution import Deposit, Teller, Transaction, Transfer


class StandingOrders:
    """Requests made during the day and carried out at night.

    A method call happens when it is made. A transaction is an object, so it can be made at
    ten in the morning and executed at midnight, and in between it waits in a queue. This
    is the "queue requests" half of GoF's intent, and it needs nothing from the
    transactions that undo did not already need: they were complete when they were made.

    The night run goes through an ordinary `Teller`, so everything done tonight is in the
    journal and can be undone tomorrow like anything else. `len(orders)` is how many wait.
    """

    def __init__(self) -> None:
        self._tonight: deque[Transaction] = deque()

    def schedule(self, transaction: Transaction) -> None:
        self._tonight.append(transaction)

    def __len__(self) -> int:
        return len(self._tonight)

    def run_through(self, teller: Teller) -> None:
        """Carry out everything scheduled, in the order it was scheduled."""
        while self._tonight:
            teller.perform(self._tonight.popleft())


def run_standing_orders() -> None:
    """Three orders are made in the morning, and nothing happens until the night run."""
    print("Standing orders")
    deniz = Account("Deniz", Money("1000.00"))
    landlord = Account("Landlord", Money("0.00"))
    savings = Account("Savings", Money("0.00"))

    orders = StandingOrders()
    orders.schedule(Transfer(deniz, landlord, Money("400.00")))
    orders.schedule(Transfer(deniz, savings, Money("100.00")))
    orders.schedule(Deposit(savings, Money("5.00")))
    print(f"Morning: {len(orders)} orders waiting. Deniz still has {deniz.balance}")

    night_run = Teller()
    orders.run_through(night_run)
    print(f"Night: Deniz {deniz.balance}, Landlord {landlord.balance}, "
          f"Savings {savings.balance}. Orders waiting: {len(orders)}")
    print(f"Night journal: [{', '.join(night_run.journal)}]")

    night_run.undo()
    print(f"Next morning, undo the last order: Savings {savings.balance}")
