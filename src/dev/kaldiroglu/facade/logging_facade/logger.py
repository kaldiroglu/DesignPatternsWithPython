"""The Facade of the logging subsystem: `Logger`, the one type application code logs through.

| GoF role          | Name                                                         |
|-------------------|--------------------------------------------------------------|
| Facade            | `Logger`, a protocol, and `FacadeLogger`, the class behind it |
| subsystem classes | everything in `engines`                                      |
| Client            | `application`                                                |

The facade has five level methods. Each takes a message with `{}` places and the values
for them; the facade fills them in only when the engine says the level is on. Each level
also has an `is_..._enabled` check, so a caller can skip building an argument that costs
time when its level is off.

The facade holds no rule of its own. Which levels are on, and where a record goes, is the
engine's decision. That is why the engine can be changed when the application starts,
with no change to the code that logs.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.facade.logging_facade.engines import (
    LogEvent,
    LoggingEngine,
    LogLevel,
    format_message,
)


@runtime_checkable
class Logger(Protocol):
    """The Facade: what application code calls to log."""

    def trace(self, message: str, *arguments: object) -> None: ...
    def is_trace_enabled(self) -> bool: ...

    def debug(self, message: str, *arguments: object) -> None: ...
    def is_debug_enabled(self) -> bool: ...

    def info(self, message: str, *arguments: object) -> None: ...
    def is_info_enabled(self) -> bool: ...

    def warn(self, message: str, *arguments: object) -> None: ...
    def is_warn_enabled(self) -> bool: ...

    def error(self, message: str, *arguments: object) -> None: ...
    def is_error_enabled(self) -> bool: ...


@dataclass(frozen=True)
class FacadeLogger:
    """The class behind `Logger`. Each level method asks the engine first, and only then
    formats the message, so a level that is off costs one check."""

    name: str
    engine: LoggingEngine

    def _log(self, level: LogLevel, message: str, arguments: tuple[object, ...]) -> None:
        if self.engine.is_enabled(self.name, level):
            self.engine.log(LogEvent(self.name, level, format_message(message, *arguments)))

    def trace(self, message: str, *arguments: object) -> None:
        self._log(LogLevel.TRACE, message, arguments)

    def is_trace_enabled(self) -> bool:
        return self.engine.is_enabled(self.name, LogLevel.TRACE)

    def debug(self, message: str, *arguments: object) -> None:
        self._log(LogLevel.DEBUG, message, arguments)

    def is_debug_enabled(self) -> bool:
        return self.engine.is_enabled(self.name, LogLevel.DEBUG)

    def info(self, message: str, *arguments: object) -> None:
        self._log(LogLevel.INFO, message, arguments)

    def is_info_enabled(self) -> bool:
        return self.engine.is_enabled(self.name, LogLevel.INFO)

    def warn(self, message: str, *arguments: object) -> None:
        self._log(LogLevel.WARN, message, arguments)

    def is_warn_enabled(self) -> bool:
        return self.engine.is_enabled(self.name, LogLevel.WARN)

    def error(self, message: str, *arguments: object) -> None:
        self._log(LogLevel.ERROR, message, arguments)

    def is_error_enabled(self) -> bool:
        return self.engine.is_enabled(self.name, LogLevel.ERROR)
