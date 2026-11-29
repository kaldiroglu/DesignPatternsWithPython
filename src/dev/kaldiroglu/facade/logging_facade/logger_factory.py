"""Where code gets a `Logger`, and where the application chooses the engine behind it.

This is a module, not a class: `get_logger` and `use_engine` are its functions, and the
engine they share is one module-level name. A Python module is created once, so the module
itself is the single place that holds the choice. A class that is never instantiated would
add nothing to it.

The engine is chosen once, when the application starts, by code that is not the code
that logs. A logger keeps the engine that was chosen when it was created. Until
`use_engine` is called, loggers print every record at `INFO` and above.
"""

from dev.kaldiroglu.facade.logging_facade.engines import (
    ConsoleLoggingEngine,
    LoggingEngine,
    LogLevel,
)
from dev.kaldiroglu.facade.logging_facade.logger import FacadeLogger, Logger

_engine: LoggingEngine = ConsoleLoggingEngine(LogLevel.INFO)


def use_engine(engine: LoggingEngine) -> None:
    """Chooses the engine that loggers created from now on will use."""
    global _engine
    _engine = engine


def get_logger(name: str) -> Logger:
    """A logger with this name. A module passes its own `__name__`."""
    return FacadeLogger(name, _engine)
