"""The subsystem behind the logging facade: levels, events, the message formatter, and the
engines that decide which records to keep and where they go.

| Name                    | What it does                                               |
|-------------------------|------------------------------------------------------------|
| `LogLevel`              | The five levels, from `TRACE` up to `ERROR`                |
| `LogEvent`              | One record: the logger's name, the level, the message      |
| `format_message`        | Puts the arguments into the `{}` places of a message       |
| `LoggingEngine`         | The protocol every engine has                              |
| `ConsoleLoggingEngine`  | Prints the records at or above a threshold                 |
| `RecordingLoggingEngine`| Keeps the records in memory, for tests                     |
| `StdlibLoggingEngine`   | Passes the records to the standard `logging` module        |

None of these classes knows about the facade. Each engine can be used on its own.
"""

import logging
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Protocol, runtime_checkable

PLACEHOLDER = "{}"


class LogLevel(IntEnum):
    """The levels, from the least severe to the most. A higher level compares greater, so
    `level >= threshold` says whether a record passes a threshold."""

    TRACE = 0
    DEBUG = 1
    INFO = 2
    WARN = 3
    ERROR = 4


@dataclass(frozen=True)
class LogEvent:
    """One record, handed from the facade to an engine, with its message already formatted."""

    logger_name: str
    level: LogLevel
    message: str


def format_message(pattern: str, *arguments: object) -> str:
    """Puts each argument, in order, into the next `{}` of `pattern`.

    `format_message("user {} sent {} messages", "john", 3)` gives
    `"user john sent 3 messages"`. Extra arguments are ignored, and a `{}` with no argument
    left stays as it is.
    """
    pieces = pattern.split(PLACEHOLDER, len(arguments))
    filled = "".join(piece + str(argument) for piece, argument in zip(pieces[:-1], arguments))
    return filled + pieces[-1]


@runtime_checkable
class LoggingEngine(Protocol):
    """The subsystem's entry point for the facade. An engine decides whether a level is on
    for a logger, and writes a record."""

    def is_enabled(self, logger_name: str, level: LogLevel) -> bool: ...

    def log(self, event: LogEvent) -> None: ...


@dataclass(frozen=True)
class ConsoleLoggingEngine:
    """An engine that prints every record at or above `threshold`."""

    threshold: LogLevel

    def is_enabled(self, logger_name: str, level: LogLevel) -> bool:
        return level >= self.threshold

    def log(self, event: LogEvent) -> None:
        print(f"[{event.level.name:<5}] {event.logger_name} - {event.message}")


@dataclass
class RecordingLoggingEngine:
    """An engine that keeps the records at or above `threshold` in memory instead of
    writing them. A test reads them from `events`."""

    threshold: LogLevel
    _events: list[LogEvent] = field(default_factory=list, init=False, repr=False)

    def is_enabled(self, logger_name: str, level: LogLevel) -> bool:
        return level >= self.threshold

    def log(self, event: LogEvent) -> None:
        self._events.append(event)

    @property
    def events(self) -> tuple[LogEvent, ...]:
        """Every record kept so far, oldest first."""
        return tuple(self._events)


def _stdlib_level(level: LogLevel) -> int:
    """The standard `logging` level for `level`. The standard module has no trace level, so
    `TRACE` is a number below `logging.DEBUG`."""
    match level:
        case LogLevel.TRACE:
            return logging.DEBUG - 5
        case LogLevel.DEBUG:
            return logging.DEBUG
        case LogLevel.INFO:
            return logging.INFO
        case LogLevel.WARN:
            return logging.WARNING
        case LogLevel.ERROR:
            return logging.ERROR


@dataclass(frozen=True)
class StdlibLoggingEngine:
    """An engine that passes each record to the standard `logging` module, under the same
    logger name. That module is a complete logging system of its own: its levels and
    handlers, which the application sets up, decide what is kept and where it goes."""

    def is_enabled(self, logger_name: str, level: LogLevel) -> bool:
        return logging.getLogger(logger_name).isEnabledFor(_stdlib_level(level))

    def log(self, event: LogEvent) -> None:
        logging.getLogger(event.logger_name).log(_stdlib_level(event.level), event.message)
