"""The runner, `python -m dev.kaldiroglu.facade`: every run name runs and prints the same
lines as its function.
"""

import re
import subprocess
import sys
from collections.abc import Iterator

import pytest
from printed import by

from dev.kaldiroglu.facade.__main__ import RUNS, main
from dev.kaldiroglu.facade.logging_facade import logger_factory
from dev.kaldiroglu.facade.logging_facade.engines import ConsoleLoggingEngine, LogLevel

MODULE = "dev.kaldiroglu.facade"

# The notification runs print the time of each audit record, so two runs differ there.
# The notification tests give those runs a fixed clock; here each time becomes one mark.
_MOMENT = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z")


def without_times(lines: list[str]) -> list[str]:
    return [_MOMENT.sub("<time>", line) for line in lines]


@pytest.fixture(autouse=True)
def restore_the_default_engine() -> Iterator[None]:
    """The rebind run chooses another engine; afterwards the default one is chosen again."""
    yield
    logger_factory.use_engine(ConsoleLoggingEngine(LogLevel.INFO))


def test_every_run_name_is_listed() -> None:
    """with no name, the runner lists every run and exits with status 0"""
    printed = by(lambda: main([]))

    assert len(printed) == len(RUNS) + 1
    assert [line.split()[0] for line in printed[1:]] == list(RUNS)


@pytest.mark.parametrize("name", list(RUNS))
def test_every_run_exits_cleanly(name: str, capsys: pytest.CaptureFixture[str]) -> None:
    """each run name, run as a module from the command line, prints something, exits 0,
    and prints the same lines as its function"""
    finished = subprocess.run([sys.executable, "-m", MODULE, name],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 0, finished.stderr
    assert finished.stdout.strip()
    assert without_times(finished.stdout.splitlines()) == without_times(by(RUNS[name]))
    assert finished.stderr == capsys.readouterr().err


def test_a_printed_time_is_recognized() -> None:
    """the times the notification runs print are the ones `without_times` removes"""
    printed = subprocess.run([sys.executable, "-m", MODULE, "notification-problem"],
                             capture_output=True, text=True, check=False).stdout

    assert len(_MOMENT.findall(printed)) == printed.count("[LOG]")


def test_an_unknown_name_exits_with_2() -> None:
    """an unknown name prints the list of runs and exits with status 2"""
    finished = subprocess.run([sys.executable, "-m", MODULE, "no-such-run"],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 2
    lines = finished.stdout.splitlines()
    assert lines[0] == "unknown run 'no-such-run'"
    assert [line.split()[0] for line in lines[2:]] == list(RUNS)


def test_one_run_for_each_slide_demo() -> None:
    """ten runs, each a different function of a Facade module"""
    assert len(RUNS) == 10
    assert len(set(RUNS.values())) == len(RUNS)
    assert all(run.__module__.startswith(f"{MODULE}.") for run in RUNS.values())
