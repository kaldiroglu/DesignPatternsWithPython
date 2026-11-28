"""Homework 2: the Mediator of an airport.

Aircraft never talk to each other. They ask the control tower for the runway, and the tower
gives it to one aircraft at a time.

Aircraft may ask from different threads, so every public method of the tower holds one
`threading.Lock`: the check "is the runway free?" and the step "give it to this aircraft"
happen together. A mediator that many objects share is also a place where threads meet.
"""

import threading
from collections import deque
from dataclasses import dataclass, field


@dataclass(eq=False)
class Aircraft:
    """A Colleague: an aircraft that wants to land or take off. It knows only the tower."""

    call_sign: str
    intent: str
    tower: ControlTower = field(repr=False)

    def request(self) -> None:
        self.tower.request(self)

    def clear(self) -> None:
        self.tower.runway_clear(self)


class ControlTower:
    """The Mediator: gives the runway to one aircraft at a time, in the order they asked."""

    def __init__(self) -> None:
        self._waiting: deque[Aircraft] = deque()
        self._log: list[str] = []
        self._on_runway: Aircraft | None = None
        self._lock = threading.Lock()

    def request(self, aircraft: Aircraft) -> None:
        with self._lock:
            if self._on_runway is None:
                self._grant(aircraft)
            else:
                self._waiting.append(aircraft)
                self._log.append(f"{aircraft.call_sign} waits")

    def runway_clear(self, aircraft: Aircraft) -> None:
        """The aircraft on the runway leaves it; raises `RuntimeError` for any other one."""
        with self._lock:
            if self._on_runway is not aircraft:
                raise RuntimeError(f"{aircraft.call_sign} is not on the runway")
            self._log.append(f"{aircraft.call_sign} clears the runway")
            self._on_runway = None
            if self._waiting:
                self._grant(self._waiting.popleft())

    def _grant(self, aircraft: Aircraft) -> None:
        self._on_runway = aircraft
        self._log.append(f"{aircraft.call_sign} may {aircraft.intent}")

    @property
    def log(self) -> tuple[str, ...]:
        with self._lock:
            return tuple(self._log)


def three_aircraft() -> None:
    """Three aircraft ask for the runway; the tower calls the next one when it is clear."""
    tower = ControlTower()
    tk1 = Aircraft("TK1", "land", tower)
    pc2 = Aircraft("PC2", "land", tower)
    aj3 = Aircraft("AJ3", "take off", tower)

    tk1.request()
    pc2.request()
    aj3.request()
    tk1.clear()
    pc2.clear()

    for line in tower.log:
        print(line)
