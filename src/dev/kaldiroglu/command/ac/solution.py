"""The wall switch: each press makes one command and runs it.

GoF roles: `Person` is the Client, `ACSwitch` the Invoker, `Command` the Command, the four
`...Command` classes are ConcreteCommands, and `domain.AirConditioner` is the Receiver.

Left open on purpose: `undo` and `redo` are declared and not yet written. Each command holds
the air conditioner and the temperature it asks for, not the temperature it replaced, which
undo would need. Writing them is an exercise.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.command.ac.domain import AirConditioner, Temperature


@runtime_checkable
class Command(Protocol):
    """The Command: run the request, and (one day) take it back or run it again."""

    def execute(self) -> None: ...

    def undo(self) -> None: ...

    def redo(self) -> None: ...


@dataclass(frozen=True)
class TurnOnCommand:
    ac: AirConditioner
    temperature: Temperature

    def execute(self) -> None:
        self.ac.turn_on(self.temperature)

    def undo(self) -> None:
        """Left open: exercise set two writes it."""

    def redo(self) -> None:
        """Left open: exercise set two writes it."""


@dataclass(frozen=True)
class TurnOffCommand:
    ac: AirConditioner

    def execute(self) -> None:
        self.ac.turn_off()

    def undo(self) -> None:
        """Left open: exercise set two writes it."""

    def redo(self) -> None:
        """Left open: exercise set two writes it."""


@dataclass(frozen=True)
class HeatCommand:
    ac: AirConditioner
    temperature: Temperature

    def execute(self) -> None:
        self.ac.turn_on_heater(self.temperature)

    def undo(self) -> None:
        """Left open: exercise set two writes it."""

    def redo(self) -> None:
        """Left open: exercise set two writes it."""


@dataclass(frozen=True)
class CoolCommand:
    ac: AirConditioner
    temperature: Temperature

    def execute(self) -> None:
        self.ac.turn_on_cooler(self.temperature)

    def undo(self) -> None:
        """Left open: exercise set two writes it."""

    def redo(self) -> None:
        """Left open: exercise set two writes it."""


class ACSwitch:
    """The Invoker. Each press makes one complete request, and the switch only runs it.

    The room it controls starts at 22 degrees.
    """

    def __init__(self) -> None:
        self._ac = AirConditioner(Temperature(22))

    def turn_on(self, temperature: int) -> None:
        self._press(TurnOnCommand(self._ac, Temperature(temperature)))

    def turn_off(self) -> None:
        self._press(TurnOffCommand(self._ac))

    def turn_on_heater(self, temperature: int) -> None:
        self._press(HeatCommand(self._ac, Temperature(temperature)))

    def turn_on_cooler(self, temperature: int) -> None:
        self._press(CoolCommand(self._ac, Temperature(temperature)))

    def _press(self, command: Command) -> None:
        command.execute()


@dataclass
class Person:
    """The Client: a person who presses the buttons of a switch, in one fixed order."""

    switch: ACSwitch

    def action(self) -> None:
        temperature = 20

        self.switch.turn_on(temperature)
        self.switch.turn_off()

        self.switch.turn_on_cooler(18)
        self.switch.turn_on_heater(25)

        self.switch.turn_on(temperature)
        self.switch.turn_on_cooler(18)
        self.switch.turn_on_cooler(25)
        self.switch.turn_on_cooler(15)
        self.switch.turn_on_heater(23)
        self.switch.turn_on_heater(20)
        self.switch.turn_on_heater(25)
        self.switch.turn_off()


def one_day() -> None:
    """A person presses the four buttons through a day, and each press runs one command."""
    Person(ACSwitch()).action()
