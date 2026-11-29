"""A logging facade whose engine is chosen by someone other than the caller, when the
application starts.
"""

import ast
import logging
import typing
from collections.abc import Iterator

import pytest
from printed import SRC, by, held_by

from dev.kaldiroglu.facade.logging_facade import application, logger_factory, rebind
from dev.kaldiroglu.facade.logging_facade.engines import (
    ConsoleLoggingEngine,
    LogEvent,
    LoggingEngine,
    LogLevel,
    RecordingLoggingEngine,
    StdlibLoggingEngine,
    format_message,
)
from dev.kaldiroglu.facade.logging_facade.logger import FacadeLogger, Logger


@pytest.fixture(autouse=True)
def restore_the_default_engine() -> Iterator[None]:
    """Each test may choose an engine; afterwards the default one is chosen again."""
    yield
    logger_factory.use_engine(ConsoleLoggingEngine(LogLevel.INFO))


def test_application_code_sees_one_type() -> None:
    """application code names only the facade, and the engine gets the record"""
    engine = RecordingLoggingEngine(LogLevel.DEBUG)
    logger_factory.use_engine(engine)

    log = logger_factory.get_logger(__name__)
    log.info("started")

    assert engine.events == (LogEvent(__name__, LogLevel.INFO, "started"),)


def test_one_choice_for_the_whole_application() -> None:
    """the engine is chosen once, and every logger made after that uses it"""
    engine = RecordingLoggingEngine(LogLevel.TRACE)
    logger_factory.use_engine(engine)

    logger_factory.get_logger("a").warn("one")
    logger_factory.get_logger("b").error("two")

    assert [event.logger_name for event in engine.events] == ["a", "b"]


def test_the_threshold_is_the_engine_s_business() -> None:
    """which levels are on is decided by the engine, not by the caller"""
    engine = RecordingLoggingEngine(LogLevel.WARN)
    logger_factory.use_engine(engine)
    log = logger_factory.get_logger("filtered")

    log.debug("invisible")
    log.info("also invisible")
    log.warn("kept")
    log.error("kept")

    assert [event.level for event in engine.events] == [LogLevel.WARN, LogLevel.ERROR]
    assert not log.is_debug_enabled()
    assert log.is_warn_enabled()


def test_placeholders_are_filled_in() -> None:
    """the {} places are filled in, in order"""
    engine = RecordingLoggingEngine(LogLevel.INFO)
    logger_factory.use_engine(engine)

    logger_factory.get_logger("fmt").info("order {} for {}", "4417", "Bora")

    assert engine.events[0].message == "order 4417 for Bora"


def test_a_level_that_is_off_formats_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    """a message is formatted only when its level is on"""
    calls: list[str] = []

    def counting_format(pattern: str, *arguments: object) -> str:
        calls.append(pattern)
        return format_message(pattern, *arguments)

    monkeypatch.setattr("dev.kaldiroglu.facade.logging_facade.logger.format_message",
                        counting_format)
    log = FacadeLogger("lazy", RecordingLoggingEngine(LogLevel.WARN))

    log.info("off {}", 1)
    log.warn("on {}", 2)

    assert calls == ["on {}"]


def test_the_guard_skips_an_expensive_argument() -> None:
    """the guard is on the facade so that an argument that costs time is never built for
    nothing"""
    engine = RecordingLoggingEngine(LogLevel.ERROR)
    logger_factory.use_engine(engine)
    log = logger_factory.get_logger("guard")

    def expensive() -> str:
        raise AssertionError("must not be called")

    assert not log.is_info_enabled()
    if log.is_info_enabled():
        log.info(expensive())
    assert engine.events == ()


def test_the_engine_can_be_swapped() -> None:
    """changing the engine changes nothing in the calling code, and the caller names only
    the `Logger` protocol"""
    first = RecordingLoggingEngine(LogLevel.INFO)
    logger_factory.use_engine(first)
    logger_factory.get_logger("swap").info("to the recorder")
    assert len(first.events) == 1

    logger_factory.use_engine(StdlibLoggingEngine())
    logger_factory.get_logger("swap").info("to the standard logging module")
    assert len(first.events) == 1, "the old engine saw nothing more"

    assert typing.is_protocol(Logger)
    assert typing.get_type_hints(logger_factory.get_logger)["return"] is Logger


def test_a_logger_keeps_the_engine_it_was_made_with() -> None:
    """a logger made before the change keeps the old engine"""
    first = RecordingLoggingEngine(LogLevel.INFO)
    logger_factory.use_engine(first)
    early = logger_factory.get_logger("early")

    logger_factory.use_engine(RecordingLoggingEngine(LogLevel.INFO))
    early.info("still to the first engine")

    assert len(first.events) == 1


def test_the_facade_is_thin() -> None:
    """the facade holds no level of its own: every decision belongs to the engine"""
    facade_logger = FacadeLogger("thin", RecordingLoggingEngine(LogLevel.INFO))

    assert not [held for held in held_by(facade_logger) if isinstance(held, LogLevel)]
    assert isinstance(facade_logger, Logger)


def test_every_engine_has_the_protocol() -> None:
    """the three engines are all `LoggingEngine`s, and none inherits from it"""
    engines = [ConsoleLoggingEngine(LogLevel.INFO), RecordingLoggingEngine(LogLevel.INFO),
               StdlibLoggingEngine()]

    assert all(isinstance(engine, LoggingEngine) for engine in engines)
    assert not [engine for engine in engines if LoggingEngine in type(engine).__mro__]


def test_the_formatter_fills_places_in_order() -> None:
    """extra arguments are ignored, and a place with no argument stays as it is"""
    assert format_message("user {} sent {} messages", "john", 3) == "user john sent 3 messages"
    assert format_message("a {} b", 1, 2) == "a 1 b"
    assert format_message("a {} b {}", 1) == "a 1 b {}"
    assert format_message("no places") == "no places"


def test_the_standard_engine_maps_the_levels() -> None:
    """the standard engine asks the standard module, with its own levels"""
    engine = StdlibLoggingEngine()
    stdlib_logger = logging.getLogger("facade.levels")
    stdlib_logger.setLevel(logging.WARNING)
    try:
        assert [engine.is_enabled("facade.levels", level) for level in LogLevel] == [
            False, False, False, True, True]
        stdlib_logger.setLevel(logging.DEBUG)
        assert [engine.is_enabled("facade.levels", level) for level in LogLevel] == [
            False, True, True, True, True]
    finally:
        stdlib_logger.setLevel(logging.NOTSET)


def imported_modules(module_name: str) -> set[str]:
    """Every module and name a source file imports, read from its syntax tree."""
    path = SRC / (module_name.replace(".", "/") + ".py")
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module:
            names |= {f"{node.module}.{alias.name}" for alias in node.names}
        elif isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
    return names


def test_the_client_imports_only_the_factory() -> None:
    """the client imports `logger_factory` and nothing from the subsystem"""
    assert imported_modules(application.__name__) == {logger_factory.__name__}


def test_the_console_run() -> None:
    """the default engine prints INFO and above; DEBUG is off"""
    name = application.__name__
    assert by(application.log_with_the_default_engine) == [
        f"[INFO ] {name} - Application starting",
        f"[INFO ] {name} - Loaded 42 rows for user john",
        f"[WARN ] {name} - Disk usage at 91%",
        f"[ERROR] {name} - Failed to reach db-primary after 3 retries",
        "is_debug_enabled() = False",
    ]


def test_the_rebind_run(capsys: pytest.CaptureFixture[str]) -> None:
    """after the change, the same call goes through the standard module, which writes to
    standard error; the run leaves no handler behind"""
    rebind.rebind_to_the_standard_module()
    printed = capsys.readouterr()

    assert printed.out.splitlines() == [
        "== Rebinding the facade to the standard logging module =="]
    assert printed.err.splitlines() == [
        "INFO: Now routed through the standard logging module - the client never changed"]
    assert logging.getLogger(rebind.__name__).handlers == []
    assert logging.getLogger(rebind.__name__).level == logging.NOTSET
