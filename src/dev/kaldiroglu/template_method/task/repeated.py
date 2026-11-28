"""A general algorithm for a task that repeats.

`Task` is the AbstractClass, and `run` is the template method: prepare, then before, the
task and after as many times as asked, waiting between repetitions, then clean up. `_do_task`
is the one primitive operation. `_prepare`, `_before`, `_after` and `_clean` are hooks: each
has a default body, and a task may override it. `Fax`, `Print` and `Scan` are the
ConcreteClasses.
"""

import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import final


@dataclass
class Task(ABC):
    """The AbstractClass: a task done `repetition` times, `interval` seconds apart.

    `run` waits only between repetitions, not after the last one. It waits on `stop`, a
    `threading.Event`: another thread that sets `stop` ends the wait at once. `run` then
    stops repeating, still calls `_clean`, and leaves `stop` set, so the caller can see that
    the task was stopped.

    If `_do_task` raises an exception, `_clean` is not called. This is the first question
    of the exercise.

    `run` is marked `@final`: a type checker reports a subclass that overrides it. Python
    does not check this when the program runs.
    """

    interval: float
    repetition: int
    stop: threading.Event = field(default_factory=threading.Event, repr=False)

    @final
    def run(self) -> None:
        """The template method."""
        self._prepare()
        for done in range(1, self.repetition + 1):
            self._before()
            self._do_task()
            self._after()
            # Wait only between repetitions, not after the last one.
            if done < self.repetition and self.stop.wait(self.interval):
                break
        self._clean()

    def _prepare(self) -> None:
        """A hook: called once, before the first repetition."""
        print("*** in prepare() ***")

    def _clean(self) -> None:
        """A hook: called once, after the last repetition."""
        print("*** in clean() ***")

    def _before(self) -> None:
        """A hook: called before each repetition."""
        print("\n- in before() -")

    def _after(self) -> None:
        """A hook: called after each repetition."""
        print("- in after() -\n")

    @abstractmethod
    def _do_task(self) -> None:
        """The primitive operation: the work itself, which every task must write."""


class Fax(Task):
    """A ConcreteClass: writes the task only."""

    def _do_task(self) -> None:
        print("I'm faxing!")


class Print(Task):
    """A ConcreteClass that also overrides the `_prepare` and `_clean` hooks."""

    def _prepare(self) -> None:
        print("*** Preparing printing! ***")

    def _clean(self) -> None:
        print("*** Cleaning printing environment. ***")

    def _do_task(self) -> None:
        print("Printing task.")


class Scan(Task):
    """A ConcreteClass: writes the task only."""

    def _do_task(self) -> None:
        print("I'm scanning!")


def client_task() -> Print:
    """The client's task: print ten times, one second apart."""
    return Print(interval=1, repetition=10)


def print_ten_times() -> None:
    """The client: runs the print task ten times, one second apart, so it takes nine seconds."""
    client_task().run()


def print_ten_times_at_once() -> None:
    """Runs the client's print task ten times with no wait, so it prints the same lines at once."""
    task = client_task()
    task.interval = 0
    task.run()
