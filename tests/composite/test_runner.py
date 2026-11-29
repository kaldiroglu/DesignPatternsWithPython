"""The runner, `python -m dev.kaldiroglu.composite`: every run name runs and prints the same
lines as its function.
"""

import subprocess
import sys

import pytest
from printed import by

from dev.kaldiroglu.composite.__main__ import RUNS, main

MODULE = "dev.kaldiroglu.composite"


def test_every_run_name_is_listed() -> None:
    """with no name, the runner lists every run and exits with status 0"""
    printed = by(lambda: main([]))

    assert len(printed) == len(RUNS) + 1
    assert [line.split()[0] for line in printed[1:]] == list(RUNS)


@pytest.mark.parametrize("name", list(RUNS))
def test_every_run_exits_cleanly(name: str) -> None:
    """each run name, run as a module from the command line, prints something, exits 0,
    and prints the same lines as its function
    """
    finished = subprocess.run([sys.executable, "-m", MODULE, name],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 0, finished.stderr
    assert finished.stdout.strip()
    assert finished.stdout.splitlines() == by(RUNS[name])


def test_an_unknown_name_exits_with_2() -> None:
    """an unknown name prints the list of runs and exits with status 2"""
    finished = subprocess.run([sys.executable, "-m", MODULE, "no-such-run"],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 2
    lines = finished.stdout.splitlines()
    assert lines[0] == "unknown run 'no-such-run'"
    assert [line.split()[0] for line in lines[2:]] == list(RUNS)


def test_one_run_for_each_slide_demo() -> None:
    """twenty-six runs, each a different function of a Composite module"""
    assert len(RUNS) == 26
    assert len(set(RUNS.values())) == len(RUNS)
    assert all(run.__module__.startswith(f"{MODULE}.") for run in RUNS.values())
