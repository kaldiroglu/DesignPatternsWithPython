"""Homework 2, a logger: thirty thousand log lines from three places in the code.

| GoF role          | Class               |
|-------------------|---------------------|
| ConcreteFlyweight | `LogSource`         |
| FlyweightFactory  | `LogSourceRegistry` |
| Client            | `Logger`, and the `LogEvent`s it keeps |

The decision is what goes in the key. With the class name alone as the key, a line from
`save()` would carry the source of `load()`, and the log would name the wrong method. The
intrinsic state is the whole call site: the logger, the class, the method and the file.
"""

import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

ROUNDS = 10_000
MOMENT = datetime(2026, 7, 28, 9, 15, tzinfo=UTC)

type Clock = Callable[[], datetime]
"""Gives the time of a log line. The run and the tests pass a fixed one."""


@dataclass(frozen=True, slots=True, eq=False)
class LogSource:
    """The ConcreteFlyweight: where a log line came from, which logger, class, method and
    file.

    A program writes millions of lines from a few hundred call sites. The text and the time
    of a line are different every time; the call site is not.
    """

    logger: str
    class_name: str
    method_name: str
    file_name: str

    def __str__(self) -> str:
        return f"{self.class_name}.{self.method_name}({self.file_name})"


@dataclass(frozen=True, slots=True)
class LogEvent:
    """One log line: the part that is different every time, and the shared source.

    Four attributes. Written the plain way it would have seven, and four of them would
    repeat a few hundred values across every line the program writes.
    """

    source: LogSource
    at: datetime
    level: str
    message: str

    def render(self) -> str:
        moment = self.at.isoformat().replace("+00:00", "Z")
        return f"{moment} {self.level} {self.source} - {self.message}"


class LogSourceRegistry:
    """The FlyweightFactory for call sites. It is safe to call from several threads,
    because logging is.

    The whole call site is the intrinsic state, so the whole call site is the key.
    """

    def __init__(self) -> None:
        self._sources: dict[tuple[str, str, str, str], LogSource] = {}
        self._lock = threading.Lock()

    def get(self, logger: str, class_name: str, method_name: str, file_name: str) -> LogSource:
        key = (logger, class_name, method_name, file_name)
        with self._lock:
            if (source := self._sources.get(key)) is None:
                source = self._sources[key] = LogSource(*key)
        return source

    def __len__(self) -> int:
        return len(self._sources)


class Logger:
    """Keeps log events, and shares the call site among all of them.

    The clock is passed in, so a test can check a time without waiting for one.
    """

    def __init__(self, registry: LogSourceRegistry, clock: Clock) -> None:
        self._registry = registry
        self._clock = clock
        self._events: list[LogEvent] = []

    def log(self, level: str, logger_name: str, class_name: str, method_name: str,
            file_name: str, message: str) -> None:
        source = self._registry.get(logger_name, class_name, method_name, file_name)
        self._events.append(LogEvent(source, self._clock(), level, message))

    @property
    def events(self) -> tuple[LogEvent, ...]:
        return tuple(self._events)

    def __len__(self) -> int:
        return len(self._events)

    @property
    def distinct_sources(self) -> int:
        return len(self._registry)


def write_the_log(logger: Logger, rounds: int = ROUNDS) -> None:
    """Writes three lines for each round, from three places in the code."""
    for i in range(rounds):
        logger.log("INFO", "orders", "OrderService", "confirm", "order_service.py",
                   f"order {i} confirmed")
        logger.log("WARN", "orders", "OrderService", "retry", "order_service.py",
                   f"retrying order {i}")
        logger.log("INFO", "billing", "InvoiceService", "issue", "invoice_service.py",
                   f"invoice for order {i}")


def three_call_sites() -> None:
    """Homework 2: thirty thousand log lines and three shared sources."""
    logger = Logger(LogSourceRegistry(), lambda: MOMENT)
    write_the_log(logger)

    events = logger.events
    call_sites = {(source.logger, source.class_name, source.method_name, source.file_name)
                  for source in (event.source for event in events)}
    source_objects = {id(event.source) for event in events}

    print(f"Log lines emitted        : {len(logger):,}")
    print(f"Call sites in the code   : {len(call_sites)}")
    print(f"LogSource objects held   : {len(source_objects)}")
    print()
    print(f"First line: {events[0].render()}")
