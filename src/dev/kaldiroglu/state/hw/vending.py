"""Homework 3: a vending machine with a coin slot and a stock of drinks.

Three states: waiting for a coin, has a coin, sold out. The homework question was what
happens to a coin put into a sold-out machine. Here it is returned at once: the sold-out
state never takes it. A second coin is returned too, and a refill makes a sold-out machine
wait for a coin again.
"""

from abc import ABC, abstractmethod


class VendingMachine:
    """The Context: the stock and the current state."""

    def __init__(self, stock: int) -> None:
        self.stock = stock
        self._state: VendingState = WaitingForCoin() if stock > 0 else SoldOut()
        self._log: list[str] = []

    @property
    def state(self) -> str:
        """The name of the current state's class."""
        return type(self._state).__name__

    @property
    def log(self) -> tuple[str, ...]:
        """What the machine did, oldest first."""
        return tuple(self._log)

    def insert_coin(self) -> None:
        self._state = self._state.insert_coin(self)

    def press_button(self) -> None:
        self._state = self._state.press_button(self)

    def refill(self, drinks: int) -> None:
        self.stock += drinks
        self._state = self._state.refilled(self)

    def _record(self, line: str) -> None:
        self._log.append(line)


class VendingState(ABC):
    """The State. Each state answers a coin and the button, and returns the next state. A
    refill changes nothing by default.
    """

    @abstractmethod
    def insert_coin(self, machine: VendingMachine) -> VendingState: ...

    @abstractmethod
    def press_button(self, machine: VendingMachine) -> VendingState: ...

    def refilled(self, machine: VendingMachine) -> VendingState:
        return self


class WaitingForCoin(VendingState):
    """A ConcreteState: no coin yet."""

    def insert_coin(self, machine: VendingMachine) -> VendingState:
        machine._record("coin accepted")
        return HasCoin()

    def press_button(self, machine: VendingMachine) -> VendingState:
        machine._record("insert a coin first")
        return self


class HasCoin(VendingState):
    """A ConcreteState: one coin in the slot."""

    def insert_coin(self, machine: VendingMachine) -> VendingState:
        machine._record("coin returned: one coin is enough")
        return self

    def press_button(self, machine: VendingMachine) -> VendingState:
        machine.stock -= 1
        machine._record("drink given")
        return WaitingForCoin() if machine.stock > 0 else SoldOut()


class SoldOut(VendingState):
    """A ConcreteState: no drinks. A coin is returned at once."""

    def insert_coin(self, machine: VendingMachine) -> VendingState:
        machine._record("coin returned: sold out")
        return self

    def press_button(self, machine: VendingMachine) -> VendingState:
        machine._record("sold out")
        return self

    def refilled(self, machine: VendingMachine) -> VendingState:
        return WaitingForCoin() if machine.stock > 0 else self


def one_drink() -> None:
    """One drink sold, the next coin returned by a sold-out machine, then a refill."""
    machine = VendingMachine(1)
    machine.press_button()
    machine.insert_coin()
    machine.insert_coin()
    machine.press_button()
    print(f"After one sale: {machine.state}")
    machine.insert_coin()
    machine.refill(5)
    print(f"After a refill: {machine.state}")
    print(f"Log: [{', '.join(machine.log)}]")
