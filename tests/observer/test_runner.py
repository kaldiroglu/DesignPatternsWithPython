"""The runner, `python -m dev.kaldiroglu.observer`: every run name runs and prints the
same lines as its function.
"""

import re
import subprocess
import sys

import pytest
from printed import by

from dev.kaldiroglu.observer.__main__ import RUNS, main

MODULE = "dev.kaldiroglu.observer"


def _without_invoice_numbers(lines: list[str]) -> list[str]:
    """The lines with each invoice number taken out: invoices are numbered in the order
    they are made, so the same run gives a different number in another process.
    """
    return [re.sub(r"no=\d+", "no=", line) for line in lines]


def test_every_run_name_is_listed() -> None:
    """with no name, the runner lists every run and exits with status 0"""
    printed = by(lambda: main([]))

    assert len(printed) == len(RUNS) + 1
    assert [line.split()[0] for line in printed[1:]] == list(RUNS)


@pytest.mark.parametrize("name", list(RUNS))
def test_every_run_exits_cleanly(name: str) -> None:
    """each run name, run as a module from the command line, prints something and exits 0"""
    finished = subprocess.run([sys.executable, "-m", MODULE, name],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 0, finished.stderr
    assert finished.stdout.strip()
    printed = _without_invoice_numbers(by(RUNS[name]))
    assert _without_invoice_numbers(finished.stdout.splitlines()) == printed


def test_an_unknown_name_exits_with_2() -> None:
    """an unknown name prints the list of runs and exits with status 2"""
    finished = subprocess.run([sys.executable, "-m", MODULE, "no-such-run"],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 2
    lines = finished.stdout.splitlines()
    assert lines[0] == "unknown run 'no-such-run'"
    assert [line.split()[0] for line in lines[2:]] == list(RUNS)
