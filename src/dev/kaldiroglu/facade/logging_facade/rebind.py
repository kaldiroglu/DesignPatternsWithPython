"""The same client code, with the standard `logging` module behind the facade.

The application chooses `StdlibLoggingEngine` once, then logs exactly as `application`
does. The records now go through the standard module, whose handlers decide where they are
written. Python's standard module splits its work the same way: code calls
`logging.getLogger(name)`, and the handlers that the application adds decide where the
records go.

Until the application sets it up, the standard module writes only `WARNING` and above. So
the run sets it up for the length of the run, as an application does when it starts: an
`INFO` level and one handler that writes `LEVEL: message` to standard error. Afterwards it
removes the handler again, so the run leaves nothing behind.
"""

import logging
from collections.abc import Iterator
from contextlib import contextmanager

from dev.kaldiroglu.facade.logging_facade import logger_factory
from dev.kaldiroglu.facade.logging_facade.engines import StdlibLoggingEngine


@contextmanager
def standard_logging_to_stderr(name: str) -> Iterator[None]:
    """Sets up the standard logger `name` to write records at `INFO` and above to standard
    error, and puts it back as it was afterwards."""
    stdlib_logger = logging.getLogger(name)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    level = stdlib_logger.level
    stdlib_logger.addHandler(handler)
    stdlib_logger.setLevel(logging.INFO)
    try:
        yield
    finally:
        stdlib_logger.removeHandler(handler)
        stdlib_logger.setLevel(level)


def rebind_to_the_standard_module() -> None:
    """The same client code, with the standard logging module behind the facade."""
    print("== Rebinding the facade to the standard logging module ==")
    logger_factory.use_engine(StdlibLoggingEngine())
    log = logger_factory.get_logger(__name__)
    with standard_logging_to_stderr(__name__):
        log.info("Now routed through the standard logging module - the client never changed")
