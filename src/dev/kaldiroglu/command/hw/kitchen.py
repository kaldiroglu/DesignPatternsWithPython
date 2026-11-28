"""Homework: orders wait on a rail, and one can be cancelled only while it waits."""

from collections import deque
from dataclasses import dataclass


class Kitchen:
    """The Receiver: it cooks, in the order it is asked."""

    def __init__(self) -> None:
        self._cooked: list[str] = []

    def cook(self, dish: str, table: int) -> None:
        self._cooked.append(f"{dish} for table {table}")

    @property
    def cooked(self) -> list[str]:
        return list(self._cooked)


@dataclass(frozen=True, eq=False)
class Order:
    """The Command: a ticket.

    The waiter writes it at the table, and the kitchen cooks it whenever the rail reaches
    it. It is complete when it is written (dish, table, kitchen), which is what lets it
    wait. Two tickets for the same dish and table are still two tickets, so an order is
    equal only to itself (`eq=False`).
    """

    kitchen: Kitchen
    dish: str
    table: int

    def execute(self) -> None:
        self.kitchen.cook(self.dish, self.table)

    def __str__(self) -> str:
        return f"{self.dish} for table {self.table}"


class OrderRail:
    """The Invoker: the rail of tickets above the kitchen pass.

    The homework asks who knows whether an order can still be cancelled. The answer is this
    class, and nobody else: an order on the rail has not started, and an order off it has.
    Cancelling is removing a ticket that has not run. The order needs no undo, because
    nothing has happened yet that would need reversing. A dish already cooked is not
    undone; it is a refund, which is a different request. `len(rail)` is how many wait.
    """

    def __init__(self) -> None:
        self._waiting: deque[Order] = deque()

    def place(self, order: Order) -> None:
        self._waiting.append(order)

    def cancel(self, order: Order) -> bool:
        """Answers False when the kitchen has already started it."""
        if order not in self._waiting:
            return False
        self._waiting.remove(order)
        return True

    def __len__(self) -> int:
        return len(self._waiting)

    def cook_next(self) -> None:
        """The kitchen takes the oldest ticket."""
        if self._waiting:
            self._waiting.popleft().execute()


def cancel_while_waiting() -> None:
    """Orders wait on a rail: one is cancelled while it waits, and one cannot be, once cooked."""
    kitchen = Kitchen()
    rail = OrderRail()
    soup = Order(kitchen, "soup", 4)
    salad = Order(kitchen, "salad", 2)
    kebab = Order(kitchen, "kebab", 4)

    rail.place(soup)
    rail.place(salad)
    rail.place(kebab)
    print(f"Orders waiting on the rail: {len(rail)}")

    rail.cook_next()
    print(f"The kitchen cooked: [{', '.join(kitchen.cooked)}]")

    print(f"Cancel the salad, still waiting: {str(rail.cancel(salad)).lower()}")
    print(f"Cancel the soup, already cooked: {str(rail.cancel(soup)).lower()}")

    rail.cook_next()
    print(f"The kitchen cooked: [{', '.join(kitchen.cooked)}]")
    print(f"Orders waiting on the rail: {len(rail)}")
