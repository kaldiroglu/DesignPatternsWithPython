"""GoF's design: a timer that notifies its observers, and two clocks that observe it.

`Subject` is the Subject, `Observer` the Observer, `ClockTimer` the ConcreteSubject, and
`DigitalClock` and `AnalogClock` the ConcreteObservers.

`Subject` is a base class, as in GoF: it holds the list of observers and the code that
tells them, and `ClockTimer` inherits both. `Observer` is a protocol: a clock does not
inherit from it, it only needs an `update` method.

The clocks pull the time from the timer after they are told something changed. This is
the pull model, from GoF implementation issue 6 (avoiding observer-specific update
protocols: the push and pull models).
"""

from typing import Protocol, runtime_checkable


@runtime_checkable
class Observer(Protocol):
    """The Observer: GoF's `Observer`, with one operation.

    The subject passes itself, so an observer that watches several subjects knows which one
    changed. That is GoF implementation issue 2 (observing more than one subject).
    """

    def update(self, changed: Subject) -> None: ...


class Subject:
    """The Subject: GoF's `Subject`. It keeps a list of observers and tells them all when
    something changes.

    It knows them only as `Observer`s. A subject and its observers can be in different
    layers, and each can change without the other. `notify` tells a copy of the list, so an
    observer that detaches while it is told does not change the loop.
    """

    _observers: list[Observer]

    def __init__(self) -> None:
        self._observers = []

    def attach(self, observer: Observer) -> None:
        self._observers.append(observer)

    def detach(self, observer: Observer) -> None:
        self._observers.remove(observer)

    def notify(self) -> None:
        """Tells every observer that this subject changed. The subject calls it itself,
        after its state has changed.
        """
        for observer in list(self._observers):
            observer.update(self)

    @property
    def observer_count(self) -> int:
        return len(self._observers)


class ClockTimer(Subject):
    """The ConcreteSubject: GoF's `ClockTimer`. It keeps the time and notifies its
    observers on every tick. It knows nothing about clocks.
    """

    _seconds: int

    def __init__(self) -> None:
        super().__init__()
        self._seconds = 0

    def tick(self) -> None:
        self._seconds += 1
        self.notify()

    @property
    def hour(self) -> int:
        return self._seconds // 3600

    @property
    def minute(self) -> int:
        return self._seconds // 60 % 60

    @property
    def second(self) -> int:
        return self._seconds % 60


class DigitalClock:
    """A ConcreteObserver: GoF's `DigitalClock`.

    It attaches itself when it is made and detaches when it is closed, so the timer never
    holds a closed clock. GoF implementation issue 4 (dangling references to deleted
    subjects) is the other side of the same rule.
    """

    def __init__(self, timer: ClockTimer, screen: list[str]) -> None:
        self._timer = timer
        self._screen = screen
        timer.attach(self)

    def update(self, changed: Subject) -> None:
        if changed is self._timer:
            t = self._timer
            self._screen.append(f"digital {t.hour:02d}:{t.minute:02d}:{t.second:02d}")

    def close(self) -> None:
        self._timer.detach(self)


class AnalogClock:
    """A ConcreteObserver: GoF's `AnalogClock`. Same timer, different drawing."""

    def __init__(self, timer: ClockTimer, screen: list[str]) -> None:
        self._timer = timer
        self._screen = screen
        timer.attach(self)

    def update(self, changed: Subject) -> None:
        if changed is self._timer:
            self._screen.append(f"analog second hand at {self._timer.second * 6} degrees")

    def close(self) -> None:
        self._timer.detach(self)


def three_ticks() -> None:
    """Two clocks observe a timer; after two ticks the analog clock is closed."""
    timer = ClockTimer()
    screen: list[str] = []
    DigitalClock(timer, screen)
    analog = AnalogClock(timer, screen)
    print(f"Observers: {timer.observer_count}")
    timer.tick()
    timer.tick()
    analog.close()
    timer.tick()
    for line in screen:
        print(line)
    print(f"Observers after the analog clock is closed: {timer.observer_count}")
