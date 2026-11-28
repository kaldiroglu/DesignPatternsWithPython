"""Homework: a remote control whose undo puts back exactly what was there."""

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from typing import ClassVar, Protocol, Self, runtime_checkable


@dataclass
class Television:
    """The Receiver. It keeps its channel and volume while it is off."""

    MAX_VOLUME: ClassVar[int] = 10

    is_on: bool = False
    channel: int = 1
    volume: int = 5

    def turn_on(self) -> None:
        self.is_on = True

    def turn_off(self) -> None:
        self.is_on = False

    def volume_up(self) -> bool:
        """Answers whether the volume changed: at the top it does not."""
        if self.volume == self.MAX_VOLUME:
            return False
        self.volume += 1
        return True

    def volume_down(self) -> bool:
        """Answers whether the volume changed: at zero it does not."""
        if self.volume == 0:
            return False
        self.volume -= 1
        return True


@runtime_checkable
class Command(Protocol):
    """The Command: what a button does when pressed, and how to take it back."""

    def execute(self) -> None: ...

    def undo(self) -> None: ...


@dataclass(frozen=True)
class TurnOn:
    tv: Television

    def execute(self) -> None:
        self.tv.turn_on()

    def undo(self) -> None:
        self.tv.turn_off()


@dataclass(frozen=True)
class TurnOff:
    """Undo needs nothing remembered: the television keeps its channel and volume while off."""

    tv: Television

    def execute(self) -> None:
        self.tv.turn_off()

    def undo(self) -> None:
        self.tv.turn_on()


@dataclass
class SelectChannel:
    """The button whose undo has to remember something: the channel that was on before.

    The request names the new channel. Only the receiver knew the old one.
    """

    tv: Television
    channel: int
    previous: int = field(default=0, init=False)

    def execute(self) -> None:
        self.previous = self.tv.channel
        self.tv.channel = self.channel

    def undo(self) -> None:
        self.tv.channel = self.previous


@dataclass
class VolumeUp:
    """Looks as if its undo is simply "volume down", and it is not.

    At the top of the range the press changes nothing, and undoing it must change nothing
    either. So the command remembers whether it moved the volume.
    """

    tv: Television
    changed: bool = field(default=False, init=False)

    def execute(self) -> None:
        self.changed = self.tv.volume_up()

    def undo(self) -> None:
        if self.changed:
            self.tv.volume_down()


@dataclass
class VolumeDown:
    """The mirror of `VolumeUp`: it remembers whether the press did anything."""

    tv: Television
    changed: bool = field(default=False, init=False)

    def execute(self) -> None:
        self.changed = self.tv.volume_down()

    def undo(self) -> None:
        if self.changed:
            self.tv.volume_up()


class RemoteControl:
    """The Invoker: buttons, and an undo button.

    Each button holds a way to make a command, not a command. A command that remembers what
    it did cannot be pressed twice and undone twice if it is the same object: the second
    press would overwrite what the first remembered. So every press makes a new one, and
    the history holds them all. This is GoF implementation issue 2 (supporting undo and
    redo): a command with state may have to be copied before it goes on the history.
    """

    def __init__(self) -> None:
        self._buttons: dict[str, Callable[[], Command]] = {}
        self._history: list[Command] = []

    def assign(self, button: str, make: Callable[[], Command]) -> None:
        self._buttons[button] = make

    def press(self, button: str) -> None:
        if button not in self._buttons:
            raise ValueError(f"nothing assigned to {button}")
        command = self._buttons[button]()
        command.execute()
        self._history.append(command)

    def undo(self) -> None:
        if self._history:
            self._history.pop().undo()

    @classmethod
    def standard_for(cls, tv: Television) -> Self:
        """A remote set up the way the homework describes it."""
        remote = cls()
        remote.assign("on", partial(TurnOn, tv))
        remote.assign("off", partial(TurnOff, tv))
        remote.assign("volume+", partial(VolumeUp, tv))
        remote.assign("volume-", partial(VolumeDown, tv))
        for channel in range(10):
            remote.assign(str(channel), partial(SelectChannel, tv, channel))
        return remote


def undo_what_was_there() -> None:
    """A remote whose undo puts back what was there, even when a press changed nothing."""
    tv = Television()
    remote = RemoteControl.standard_for(tv)

    remote.press("on")
    remote.press("7")
    print(f"On, then channel 7. Channel: {tv.channel}")
    remote.undo()
    print(f"Undo. Channel: {tv.channel} (the command remembered the channel before)")

    for _ in range(6):
        remote.press("volume+")
    print(f"Volume up six times from 5. Volume: {tv.volume} (the top is {Television.MAX_VOLUME})")
    remote.undo()
    print(f"Undo the last press, which changed nothing. Volume: {tv.volume}")
    remote.undo()
    print(f"Undo once more. Volume: {tv.volume}")

    remote.press("off")
    remote.undo()
    print(f"Off, then undo. The television is on: {str(tv.is_on).lower()}")
