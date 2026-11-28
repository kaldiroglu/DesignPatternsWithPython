"""Homework 1: an air conditioner that is off, idle, cooling or heating.

The user turns it on and off and sets a target; a sensor reports the room temperature.
Which state comes next depends on the room and the target, so the states decide it. The
homework question was where the "which state now?" rule lives. It lives in `running()`,
one function: every running state uses the same rule, so it is written once. The context
only passes requests on and keeps the temperatures.
"""

from typing import ClassVar


class AirConditioner:
    """The Context: the target, the room temperature and the current state."""

    def __init__(self, room: int) -> None:
        self._state: AcState = OFF
        self._target = 22
        self._room = room
        self._log: list[str] = []

    @property
    def state(self) -> str:
        return self._state.name

    @property
    def target(self) -> int:
        return self._target

    @target.setter
    def target(self, target: int) -> None:
        """The user sets a new target, and the state may change."""
        self._target = target
        self._state = self._state.changed(self)

    @property
    def room(self) -> int:
        return self._room

    @room.setter
    def room(self, room: int) -> None:
        """The sensor reports a new room temperature, and the state may change."""
        self._room = room
        self._state = self._state.changed(self)

    @property
    def log(self) -> tuple[str, ...]:
        """Each state change, oldest first."""
        return tuple(self._log)

    def power_on(self) -> None:
        self._state = self._state.power_on(self)

    def power_off(self) -> None:
        self._state = self._state.power_off(self)

    def _record(self, line: str) -> None:
        self._log.append(line)


class AcState:
    """The State. By default power on changes nothing, power off turns it off, and a new
    target or room temperature chooses the running state again.
    """

    name: ClassVar[str]

    def power_on(self, ac: AirConditioner) -> AcState:
        return self

    def power_off(self, ac: AirConditioner) -> AcState:
        ac._record("off")
        return OFF

    def changed(self, ac: AirConditioner) -> AcState:
        """The target or the room temperature changed."""
        return running(ac)


class Off(AcState):
    """A ConcreteState: off. A new target is kept, and nothing runs."""

    name: ClassVar[str] = "off"

    def power_on(self, ac: AirConditioner) -> AcState:
        return running(ac)

    def power_off(self, ac: AirConditioner) -> AcState:
        return self

    def changed(self, ac: AirConditioner) -> AcState:
        return self


class Idle(AcState):
    """A ConcreteState: on, and the room is at the target."""

    name: ClassVar[str] = "idle"


class Cooling(AcState):
    """A ConcreteState: on, and the room is warmer than the target."""

    name: ClassVar[str] = "cooling"


class Heating(AcState):
    """A ConcreteState: on, and the room is colder than the target."""

    name: ClassVar[str] = "heating"


OFF, IDLE, COOLING, HEATING = Off(), Idle(), Cooling(), Heating()
"""One shared object per state: a state holds no data."""


def running(ac: AirConditioner) -> AcState:
    """The running state that fits the room and the target: the one "which state now?" rule."""
    if ac.room > ac.target:
        next_state = COOLING
    elif ac.room < ac.target:
        next_state = HEATING
    else:
        next_state = IDLE
    ac._record(f"{next_state.name} (room {ac.room}, target {ac.target})")
    return next_state


def warm_room() -> None:
    """On in a warm room, the room cools, a higher target, then off and a new target."""
    ac = AirConditioner(26)
    ac.power_on()
    print(f"On in a 26 degree room, target 22: {ac.state}")
    ac.room = 22
    print(f"The room is now 22:                {ac.state}")
    ac.target = 24
    print(f"The target is now 24:              {ac.state}")
    ac.power_off()
    ac.target = 20
    print(f"Off, then the target is set to 20: {ac.state}")
    print(f"Log: [{', '.join(ac.log)}]")
