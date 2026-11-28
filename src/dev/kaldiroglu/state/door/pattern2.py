"""A manager decides: the door asks `DoorStateManager.next(state, request)` for its next state.

`Door` is the Context, `DoorState` the State, and `OpenDoor` and `ClosedDoor` the
ConcreteStates. A state does the work of a request and knows no other state. The manager's
table is a `dict` from a state and a request to the next state, so a new state or a new
request is new lines in the table, and the existing states do not change.
"""

from enum import Enum, auto
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.state.door.common import story


class Request(Enum):
    """The requests a door takes."""

    OPEN = auto()
    CLOSE = auto()


@runtime_checkable
class DoorState(Protocol):
    """The State: it does the work of a request. It does not choose the next state."""

    def open(self) -> None: ...

    def close(self) -> None: ...

    @property
    def is_open(self) -> bool: ...


class OpenDoor:
    """The open state. It knows no other state and does not change the door."""

    def open(self) -> None:
        print("Door is already open.")

    def close(self) -> None:
        pass

    @property
    def is_open(self) -> bool:
        return True


class ClosedDoor:
    """The closed state. It knows no other state and does not change the door."""

    def open(self) -> None:
        pass

    def close(self) -> None:
        print("Door is already closed.")

    @property
    def is_open(self) -> bool:
        return False


class DoorStateManager:
    """The one place that decides the next state.

    Its table maps a state and a request to the next state. A request with no line in the
    table keeps the state.
    """

    def __init__(self) -> None:
        open_door, closed_door = OpenDoor(), ClosedDoor()
        self.initial: DoorState = closed_door
        self._next: dict[tuple[DoorState, Request], DoorState] = {
            (closed_door, Request.OPEN): open_door,
            (open_door, Request.CLOSE): closed_door,
        }

    def next(self, current: DoorState, request: Request) -> DoorState:
        return self._next.get((current, request), current)


class Door:
    """The Context. It passes each request to its state, which does the work, and then asks
    the manager for the next state.
    """

    def __init__(self) -> None:
        self._manager = DoorStateManager()
        self._state = self._manager.initial

    def open(self) -> None:
        self._state.open()
        self._state = self._manager.next(self._state, Request.OPEN)

    def close(self) -> None:
        self._state.close()
        self._state = self._manager.next(self._state, Request.CLOSE)

    @property
    def is_open(self) -> bool:
        return self._state.is_open


def open_and_close() -> None:
    """A manager decides: the door asks the manager's table for its next state."""
    story(Door())
