"""The runner, `python -m dev.kaldiroglu.strategy`: every run name runs, and the two runs
that only the runner has print the figures the course quotes.
"""

import subprocess
import sys

import pytest
from printed import by

from dev.kaldiroglu.strategy.__main__ import RUNS, main

MODULE = "dev.kaldiroglu.strategy"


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
    assert finished.stdout.splitlines() == by(RUNS[name])


def test_an_unknown_name_exits_with_2() -> None:
    """an unknown name prints the list of runs and exits with status 2"""
    finished = subprocess.run([sys.executable, "-m", MODULE, "no-such-run"],
                              capture_output=True, text=True, check=False)

    assert finished.returncode == 2
    lines = finished.stdout.splitlines()
    assert lines[0] == "unknown run 'no-such-run'"
    assert [line.split()[0] for line in lines[2:]] == list(RUNS)


def test_the_gof_run_compares_the_compositors() -> None:
    """the gof run sets the compositors side by side with the composition that has a flag"""
    assert by(RUNS["gof"]) == [
        "GoF's motivation sentence, in a 26-column measure.",
        "",
        "SimpleCompositor: 4 lines, worst gap 8",
        "  |A document editor breaks a|",
        "  |stream of text into lines |",
        "  |and there are many        |",
        "  |algorithms for it         |",
        "",
        "TeXCompositor: 4 lines, worst gap 5",
        "  |A document editor breaks  |",
        "  |a stream of text into     |",
        "  |lines and there are many  |",
        "  |algorithms for it         |",
        "",
        "ArrayCompositor(6): 6 to the first row, 33 wide in a 26-column measure",
        "",
        "The same document, compositor replaced: now TeXCompositor",
        "The naive Composition lays the paragraph out the same way:"
        " fast identical, quality identical",
    ]


def test_the_sorting_run_compares_the_two_designs() -> None:
    """the sorting run shows both designs choosing the same sorter at four sizes"""
    assert by(RUNS["sorting"]) == [
        "size        naive        context      sorted",
        "10          BubbleSort   BubbleSort   True",
        "99          BubbleSort   BubbleSort   True",
        "100         QuickSort    QuickSort    True",
        "5000        QuickSort    QuickSort    True",
        "",
        "Thresholds: bubble below 100, the library from 1000000.",
        "For a billion elements, without allocating them: LibrarySort",
    ]
