"""Homework 1: the Mediator of a bank branch.

Customers and tellers never look for each other. A customer who arrives takes a number from
the queue manager; a teller who becomes free tells the manager. The manager keeps the
waiting customers and the idle tellers, and pairs them in arrival order.
"""

from collections import deque
from dataclasses import dataclass, field


@dataclass(eq=False)
class Customer:
    """A Colleague: a customer. It knows the queue manager, not the tellers."""

    name: str
    manager: QueueManager = field(repr=False)
    number: int = field(default=0, init=False)

    def arrive(self) -> None:
        self.manager.arrive(self)


@dataclass(eq=False)
class Teller:
    """A Colleague: a teller. It knows the queue manager, not the customers."""

    name: str
    manager: QueueManager = field(repr=False)

    def free(self) -> None:
        self.manager.teller_free(self)


class QueueManager:
    """The Mediator: gives out numbers, and pairs customers and tellers in arrival order."""

    def __init__(self) -> None:
        self._waiting: deque[Customer] = deque()
        self._idle: deque[Teller] = deque()
        self._log: list[str] = []
        self._next_number = 1

    def arrive(self, customer: Customer) -> None:
        customer.number = self._next_number
        self._next_number += 1
        self._log.append(f"{customer.name} takes number {customer.number}")
        if self._idle:
            self._pair(self._idle.popleft(), customer)
        else:
            self._waiting.append(customer)

    def teller_free(self, teller: Teller) -> None:
        if self._waiting:
            self._pair(teller, self._waiting.popleft())
        else:
            self._idle.append(teller)
            self._log.append(f"{teller.name} waits for a customer")

    def _pair(self, teller: Teller, customer: Customer) -> None:
        self._log.append(f"{teller.name} calls number {customer.number} ({customer.name})")

    @property
    def log(self) -> tuple[str, ...]:
        return tuple(self._log)


def two_tellers() -> None:
    """Two tellers and three customers meet only through the queue manager."""
    manager = QueueManager()
    first = Teller("Teller 1", manager)
    second = Teller("Teller 2", manager)
    ayse = Customer("Ayse", manager)
    mert = Customer("Mert", manager)
    deniz = Customer("Deniz", manager)

    first.free()
    ayse.arrive()
    mert.arrive()
    deniz.arrive()
    second.free()
    first.free()

    for line in manager.log:
        print(line)
