"""A client of the logging facade. It imports `logger_factory` and nothing from the
subsystem: no engine, no event, no formatter. The code below logs the same way whatever
engine the application has chosen.
"""

from dev.kaldiroglu.facade.logging_facade import logger_factory

log = logger_factory.get_logger(__name__)


def _expensive_dump() -> str:
    """Stands for work that costs time, such as turning a large request into text."""
    return "...lots of expensive-to-build detail..."


def log_with_the_default_engine() -> None:
    """The client logs through the facade; the default engine prints INFO and above."""
    log.info("Application starting")
    log.info("Loaded {} rows for user {}", 42, "john")
    log.warn("Disk usage at {}%", 91)
    log.error("Failed to reach {} after {} retries", "db-primary", 3)

    # DEBUG is below the default threshold. The {} form already skips building the
    # message, but Python still works out every argument before the call. So an argument
    # that costs time is guarded with is_debug_enabled().
    if log.is_debug_enabled():
        log.debug("Full request dump: {}", _expensive_dump())
    print(f"is_debug_enabled() = {log.is_debug_enabled()}")
