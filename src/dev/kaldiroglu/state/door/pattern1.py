"""The states decide: each state knows the other one and tells the door to change.

`Door` is the Context, `DoorState` the State, and `OpenDoor` and `ClosedDoor` the
ConcreteStates. Each state holds its door, so every door makes its own two state objects.
"""

from typing import Protocol, runtime_checkable

from dev.kaldiroglu.state.door.common import story


@runtime_checkable
class DoorState(Protocol):
    """The State: only the requests a door takes. The wiring is not part of it."""

    def open(self) -> None: ...

    def close(self) -> None: ...

    @property
    def is_open(self) -> bool: ...


class WiredState:
    """What both states share: the door they change, and the two states they move it to.
    Only `Door` calls `_wire`, when it makes its states.
    """

    door: Door
    open_state: DoorState
    closed_state: DoorState

    def _wire(self, door: Door, open_state: DoorState, closed_state: DoorState) -> None:
        self.door = door
        self.open_state = open_state
        self.closed_state = closed_state


class OpenDoor(WiredState):
    """The open state. It knows the closed state, and moves the door there itself."""

    def open(self) -> None:
        print("Door is already open.")

    def close(self) -> None:
        self.door._change_state(self.closed_state)

    @property
    def is_open(self) -> bool:
        return True


class ClosedDoor(WiredState):
    """The closed state. It knows the open state, and moves the door there itself."""

    def open(self) -> None:
        self.door._change_state(self.open_state)

    def close(self) -> None:
        print("Door is already closed.")

    @property
    def is_open(self) -> bool:
        return False


class Door:
    """The Context. It passes each request to its state, and the state changes it."""

    def __init__(self) -> None:
        self._open_state = OpenDoor()
        self._closed_state = ClosedDoor()
        for state in (self._open_state, self._closed_state):
            state._wire(self, self._open_state, self._closed_state)
        self._state: DoorState = self._closed_state

    def open(self) -> None:
        self._state.open()

    def close(self) -> None:
        self._state.close()

    @property
    def is_open(self) -> bool:
        return self._state.is_open

    def _change_state(self, state: DoorState) -> None:
        """The states call it to move the door; clients do not."""
        self._state = state


def open_and_close() -> None:
    """The states decide: each state moves the door to the other state."""
    story(Door())
