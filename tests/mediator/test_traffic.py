"""The traffic police officer. Most tests run on one thread, with a small vehicle that only
records what it was told. Two run real threads.
"""

import threading
import time
from dataclasses import dataclass

from printed import by, tidy_code_of

from dev.kaldiroglu.mediator.traffic import junction
from dev.kaldiroglu.mediator.traffic.junction import (
    Car,
    Junction,
    TrafficMediator,
    TrafficPolice,
    Vehicle,
)


@dataclass
class Recorder:
    """A vehicle that records what the officer told it."""

    name: str
    told: list[str]

    def approach(self) -> None:
        self.told.append(f"{self.name} approaches")

    def proceed(self) -> None:
        self.told.append(f"{self.name} proceeds")

    def stop(self) -> None:
        self.told.append(f"{self.name} stops")


def test_the_officer_tells_the_next_car() -> None:
    """the officer tells the first waiting car to proceed, and that car does not ask again"""
    told: list[str] = []
    officer = TrafficPolice("Ali", Junction("Main Square"))
    first, second = Recorder("first", told), Recorder("second", told)

    officer.ask_permit_to_pass(first)
    officer.ask_permit_to_pass(second)
    officer.done(first)

    assert told == ["first proceeds", "second stops", "second proceeds"]


def test_waiting_cars_pass_in_order() -> None:
    """cars pass in the order they asked"""
    told: list[str] = []
    officer = TrafficPolice("Ali", Junction("Main Square"))
    first, second, third = (Recorder(name, told) for name in ("first", "second", "third"))

    officer.ask_permit_to_pass(first)
    officer.ask_permit_to_pass(second)
    officer.ask_permit_to_pass(third)
    officer.done(first)
    officer.done(second)

    assert told == ["first proceeds", "second stops", "third stops",
                    "second proceeds", "third proceeds"]


def test_the_junction_stays_busy_until_the_last_car() -> None:
    """the junction stays busy from one car to the next, and is free after the last"""
    told: list[str] = []
    square = Junction("Main Square")
    officer = TrafficPolice("Ali", square)
    first, second, late = (Recorder(name, told) for name in ("first", "second", "late"))

    officer.ask_permit_to_pass(first)
    officer.ask_permit_to_pass(second)
    officer.done(first)
    assert square.busy

    officer.ask_permit_to_pass(late)
    assert told[-1] == "late stops"

    officer.done(second)
    officer.done(late)
    assert not square.busy


class SlowJunction(Junction):
    """A junction that pauses after each read of `busy`. A car that reads it keeps an old
    answer for a moment, so an officer that checked and set `busy` without its lock would
    let several cars in. The pause is 0.1 milliseconds.
    """

    @property
    def busy(self) -> bool:
        busy = self._busy
        time.sleep(0.0001)
        return busy

    @busy.setter
    def busy(self, busy: bool) -> None:
        self._busy = busy


@dataclass
class Permit:
    """A vehicle that counts the cars the officer let into the junction, and waits for its
    own permit.
    """

    given: threading.Event
    inside: list[int]
    counting: threading.Lock

    def approach(self) -> None: ...

    def proceed(self) -> None:
        with self.counting:
            self.inside.append(self.inside[-1] + 1)
        self.given.set()

    def stop(self) -> None: ...

    def leave(self) -> None:
        with self.counting:
            self.inside.append(self.inside[-1] - 1)


def test_one_at_a_time_under_threads() -> None:
    """200 threads: every one passes, and never two in the junction at once"""
    officer = TrafficPolice("Ali", SlowJunction("Main Square"))
    counting = threading.Lock()
    inside = [0]                       # how many cars are in the junction, after each change
    passed: list[int] = []

    def drive(number: int) -> None:
        vehicle = Permit(threading.Event(), inside, counting)
        officer.ask_permit_to_pass(vehicle)
        vehicle.given.wait()
        time.sleep(0.0001)             # in the junction, so a second car would overlap
        passed.append(number)
        vehicle.leave()
        officer.done(vehicle)

    threads = [threading.Thread(target=drive, args=(number,)) for number in range(200)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=5)

    assert not any(thread.is_alive() for thread in threads), "a car was never told to go"
    assert sorted(passed) == list(range(200))
    assert max(inside) == 1
    assert inside[-1] == 0
    assert not officer.junction.busy


def test_five_cars_output() -> None:
    """the traffic run: five cars, each asks once and each passes once; the first car to
    ask does not stop
    """
    lines = by(lambda: junction.five_cars(passing=0.01))

    assert lines[:3] == ["Junction Flower created.", "TrafficPolice Mehmet created.", ""]
    for car in (f"Car Car{i}" for i in range(5)):
        assert lines.count(f"{car} is approaching the junction.") == 1
        assert lines.count(f"{car} is asking permit to pass the junction.") == 1
        assert lines.count(f"{car} is proceeding through the junction.") == 1
    assert sum(line.endswith("is asking permit to pass the junction.") for line in lines) == 5
    assert sum(line.endswith("is proceeding through the junction.") for line in lines) == 5
    assert sum(line.endswith("has stopped.") for line in lines) <= 4
    assert len(lines) == 3 + 15 + sum(line.endswith("has stopped.") for line in lines)


def test_a_car_knows_only_the_mediator() -> None:
    """a colleague knows only the mediator: `Car` names no junction class and has no loop;
    the car and the officer fit their protocols
    """
    car = tidy_code_of(Car)

    assert "Junction" not in car
    assert "while" not in car
    assert "for" not in car.split()
    officer = TrafficPolice("Ali", Junction("Main Square"))
    assert isinstance(officer, TrafficMediator)
    assert isinstance(Car("Car0", officer), Vehicle)
