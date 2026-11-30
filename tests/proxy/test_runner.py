"""The runner, `python -m dev.kaldiroglu.proxy`: every run name runs and prints the same
lines as its function.
"""

import subprocess
import sys

import pytest
from printed import by

from dev.kaldiroglu.proxy.__main__ import RUNS, main

MODULE = "dev.kaldiroglu.proxy"


def test_every_run_name_is_listed() -> None:
    """with no name, the runner lists every run and exits with status 0"""
    printed = by(lambda: main([]))

    assert len(printed) == len(RUNS) + 1
    assert [line.split()[0] for line in printed[1:]] == list(RUNS)


def test_the_summaries_start_in_one_column() -> None:
    """each run's summary is the first line of its docstring, and all start in one
    column"""
    printed = by(lambda: main([]))
    width = max(map(len, RUNS))

    for line, (name, run) in zip(printed[1:], RUNS.items(), strict=True):
        assert line == f"  {name:<{width}} {(run.__doc__ or '').strip().splitlines()[0]}"


@pytest.mark.parametrize("name", list(RUNS))
def test_every_run_exits_cleanly(name: str, capsys: pytest.CaptureFixture[str]) -> None:
    """each run name, run as a module from the command line, prints something, exits 0,
    and prints the same lines as its function"""
    finished = subprocess.run([sys.executable, "-m", MODULE, name],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 0, finished.stderr
    assert finished.stdout.strip()
    assert finished.stdout.splitlines() == by(RUNS[name])
    assert finished.stderr == capsys.readouterr().err


def test_an_unknown_name_exits_with_2() -> None:
    """an unknown name prints the list of runs and exits with status 2"""
    finished = subprocess.run([sys.executable, "-m", MODULE, "no-such-run"],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 2
    lines = finished.stdout.splitlines()
    assert lines[0] == "unknown run 'no-such-run'"
    assert [line.split()[0] for line in lines[2:]] == list(RUNS)


def test_one_run_for_each_slide_demo() -> None:
    """twelve runs, each a different function of a Proxy module"""
    assert len(RUNS) == 12
    assert len(set(RUNS.values())) == len(RUNS)
    assert all(run.__module__.startswith(f"{MODULE}.") for run in RUNS.values())
