"""The runner, `python -m dev.kaldiroglu.flyweight`: every run name runs and prints the same
lines as its function.
"""

import re
import subprocess
import sys

import pytest
from printed import by

from dev.kaldiroglu.flyweight.__main__ import RUNS, main

MODULE = "dev.kaldiroglu.flyweight"

# The pool run's ten requests run on ten threads. Which request gets which connection, the
# order of the request lines, and so how many requests are served before the time limit,
# change from one run to the next. `tests/flyweight/test_pool.py` checks those lines with
# no time limit; here each of them becomes one mark.
_BY_THE_THREADS = re.compile(
    r"^(Request #\d+ .*"
    r"|Requests served +: \d+"
    r"|Requests timed out +: \d+"
    r"|Three connections served \d+ requests .*)$")


def without_thread_order(lines: list[str]) -> list[str]:
    return [_BY_THE_THREADS.sub("<threads>", line) for line in lines]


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
    assert without_thread_order(finished.stdout.splitlines()) == without_thread_order(
        by(RUNS[name]))
    assert finished.stderr == capsys.readouterr().err


def test_only_the_pool_run_depends_on_the_threads() -> None:
    """the lines the runner test marks are printed by the pool run and by no other run"""
    printed = {name: by(run) for name, run in RUNS.items()}
    marked = {name for name, lines in printed.items() if without_thread_order(lines) != lines}

    assert marked == {"pool"}


def test_an_unknown_name_exits_with_2() -> None:
    """an unknown name prints the list of runs and exits with status 2"""
    finished = subprocess.run([sys.executable, "-m", MODULE, "no-such-run"],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 2
    lines = finished.stdout.splitlines()
    assert lines[0] == "unknown run 'no-such-run'"
    assert [line.split()[0] for line in lines[2:]] == list(RUNS)


def test_one_run_for_each_slide_demo() -> None:
    """twelve runs, each a different function of a Flyweight module"""
    assert len(RUNS) == 12
    assert len(set(RUNS.values())) == len(RUNS)
    assert all(run.__module__.startswith(f"{MODULE}.") for run in RUNS.values())
