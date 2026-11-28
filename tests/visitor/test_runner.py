"""The runner, `python -m dev.kaldiroglu.visitor`: every run name runs and prints the same
lines as its function.
"""

import random
import subprocess
import sys

import pytest
from printed import by

from dev.kaldiroglu.visitor.__main__ import RUNS, main

MODULE = "dev.kaldiroglu.visitor"
RANDOM_RUNS = {"file-problem", "file-solution", "factory"}
"""The runs that choose at random, so two processes print different lines."""
SEED = 7


def _run_seeded(name: str) -> str:
    """What the run prints in its own process, with the random numbers seeded with SEED."""
    program = (f"import random; random.seed({SEED});"
               f" from {MODULE}.__main__ import main; main([{name!r}])")
    finished = subprocess.run([sys.executable, "-c", program],
                              capture_output=True, text=True, check=True)
    return finished.stdout


def test_every_run_name_is_listed() -> None:
    """with no name, the runner lists every run and exits with status 0"""
    printed = by(lambda: main([]))

    assert len(printed) == len(RUNS) + 1
    assert [line.split()[0] for line in printed[1:]] == list(RUNS)


@pytest.mark.parametrize("name", list(RUNS))
def test_every_run_exits_cleanly(name: str) -> None:
    """each run name, run as a module from the command line, prints something and exits 0,
    and prints the same lines as its function; a run that chooses at random is compared
    with both processes seeded alike
    """
    finished = subprocess.run([sys.executable, "-m", MODULE, name],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 0, finished.stderr
    assert finished.stdout.strip()
    if name in RANDOM_RUNS:
        state = random.getstate()
        try:
            random.seed(SEED)
            printed = by(RUNS[name])
        finally:
            random.setstate(state)
        assert _run_seeded(name).splitlines() == printed
    else:
        assert finished.stdout.splitlines() == by(RUNS[name])


def test_an_unknown_name_exits_with_2() -> None:
    """an unknown name prints the list of runs and exits with status 2"""
    finished = subprocess.run([sys.executable, "-m", MODULE, "no-such-run"],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 2
    lines = finished.stdout.splitlines()
    assert lines[0] == "unknown run 'no-such-run'"
    assert [line.split()[0] for line in lines[2:]] == list(RUNS)
