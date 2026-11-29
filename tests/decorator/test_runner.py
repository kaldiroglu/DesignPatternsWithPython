"""The runner, `python -m dev.kaldiroglu.decorator`: every run name runs and prints the same
lines as its function.
"""

import subprocess
import sys

import pytest
from printed import by

from dev.kaldiroglu.decorator.__main__ import RUNS, main

MODULE = "dev.kaldiroglu.decorator"


def test_every_run_name_is_listed() -> None:
    """with no name, the runner lists every run and exits with status 0"""
    printed = by(lambda: main([]))

    assert len(printed) == len(RUNS) + 1
    assert [line.split()[0] for line in printed[1:]] == list(RUNS)


def test_the_list_is_aligned_on_the_longest_name() -> None:
    """each summary starts in the column after the longest run name"""
    width = max(map(len, RUNS))
    printed = by(lambda: main([]))

    for line, run in zip(printed[1:], RUNS.values(), strict=True):
        assert line[2 + width + 1:] == (run.__doc__ or "").strip().splitlines()[0]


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
    """thirty-three runs, each a different function of a Decorator module"""
    assert len(RUNS) == 33
    assert len(set(RUNS.values())) == len(RUNS)
    assert all(run.__module__.startswith(f"{MODULE}.") for run in RUNS.values())
