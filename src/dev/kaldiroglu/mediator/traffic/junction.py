"""A traffic police officer lets one car at a time through a junction.

A car asks once. If the junction is free, the officer tells it to proceed. If not, the
officer tells it to stop and keeps it in a queue, and the car waits. When a car is done,
the officer tells the first waiting car to proceed. So no car polls, cars pass in the order
they asked, and the junction stays busy while it passes from one car to the next.

Every car calls the officer from its own thread. The officer makes each decision while it
holds one `threading.Lock`: the check "is the junction free?" and the step "mark it busy"
happen together. It calls the car after it lets go of the lock, so a car does not hold up
the others.
"""

import threading
import time
from collections import deque
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@runtime_checkable
class Vehicle(Protocol):
    """The Colleague: what the officer can tell a car."""

    def approach(self) -> None: ...

    def proceed(self) -> None: ...

    def stop(self) -> None: ...


@runtime_checkable
class TrafficMediator(Protocol):
    """The Mediator: a vehicle asks it for permission, and says when it is through."""

    def ask_permit_to_pass(self, vehicle: Vehicle) -> None: ...

    def done(self, vehicle: Vehicle) -> None: ...


@dataclass
class Junction:
    """The shared resource: a junction that is busy or free."""

    name: str
    busy: bool = False


class TrafficPolice:
    """The ConcreteMediator: keeps the junction busy or free, and the waiting cars in order."""

    def __init__(self, name: str, junction: Junction) -> None:
        self.name = name
        self.junction = junction
        self._waiting: deque[Vehicle] = deque()
        self._lock = threading.Lock()

    def ask_permit_to_pass(self, vehicle: Vehicle) -> None:
        with self._lock:
            granted = not self.junction.busy
            if granted:
                self.junction.busy = True
            else:
                self._waiting.append(vehicle)
        if granted:
            vehicle.proceed()
        else:
            vehicle.stop()

    def done(self, vehicle: Vehicle) -> None:
        with self._lock:
            following = self._waiting.popleft() if self._waiting else None
            if following is None:
                self.junction.busy = False
        if following is not None:
            following.proceed()


_PRINTING = threading.Lock()
"""Five threads print; each line is printed whole, while this lock is held."""


class Car:
    """A ConcreteColleague: a car that knows only the mediator.

    It asks once, then waits for its permit, a `threading.Event`, until the officer tells it
    to proceed. So it does not poll.
    """

    def __init__(self, name: str, mediator: TrafficMediator, passing: float = 0.1) -> None:
        self.name = name
        self._mediator = mediator
        self._passing = passing
        self._permit = threading.Event()

    def _say(self, what: str) -> None:
        with _PRINTING:
            print(f"Car {self.name} {what}")

    def approach(self) -> None:
        self._say("is approaching the junction.")

    def proceed(self) -> None:
        """Called by the officer, often on another car's thread. It only lets this car go."""
        self._permit.set()

    def stop(self) -> None:
        self._say("has stopped.")

    def run(self) -> None:
        """What the car does on its own thread: approach, ask, wait, pass, and say done."""
        self.approach()
        self._say("is asking permit to pass the junction.")
        self._mediator.ask_permit_to_pass(self)
        self._permit.wait()
        self._say("is proceeding through the junction.")
        time.sleep(self._passing)
        self._mediator.done(self)


def five_cars(passing: float = 0.1) -> None:
    """Five cars, each on its own thread, ask one officer to pass one junction.

    Each car takes `passing` seconds to pass; a test makes it shorter. The threads decide the
    order of the lines, so it changes from run to run.
    """
    junction = Junction("Flower")
    print(f"Junction {junction.name} created.")
    police = TrafficPolice("Mehmet", junction)
    print(f"TrafficPolice {police.name} created.")
    print()

    cars = [threading.Thread(target=Car(f"Car{i}", police, passing).run) for i in range(5)]
    for car in cars:
        car.start()
    for car in cars:
        car.join()
