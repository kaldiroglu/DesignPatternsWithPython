"""The repeated task: the order of the steps, the waits between repetitions, and a stop."""

import inspect
import threading
import time

import pytest
from printed import by

from dev.kaldiroglu.template_method.task import repeated
from dev.kaldiroglu.template_method.task.repeated import Fax, Print, Scan, Task, client_task

HOOKS = ["_prepare", "_before", "_after", "_clean"]


class CountingStop(threading.Event):
    """A stop event that records each wait and returns at once, as if each wait had ended."""

    def __init__(self) -> None:
        super().__init__()
        self.waits: list[float | None] = []

    def wait(self, timeout: float | None = None) -> bool:
        self.waits.append(timeout)
        return self.is_set()


def methods_defined_in(cls: type) -> set[str]:
    """The names of the methods the class itself defines, without the double-underscore ones."""
    return {name for name, member in vars(cls).items()
            if inspect.isfunction(member) and not name.startswith("__")}


def test_the_client_prints_ten_times_with_nine_waits() -> None:
    """the client runs a print task ten times, one second apart: nine waits, none after the last"""
    task = client_task()
    task.stop = CountingStop()

    lines = by(task.run)

    assert lines.count("Printing task.") == 10
    assert lines.count("- in before() -") == 10
    assert lines.count("- in after() -") == 10
    assert lines[0] == "*** Preparing printing! ***"
    assert lines[-1] == "*** Cleaning printing environment. ***"
    assert task.stop.waits == [1] * 9


def test_the_waits_take_their_time() -> None:
    """ten repetitions a tenth of a second apart take nine tenths, not ten"""
    start = time.perf_counter()
    by(Print(interval=0.1, repetition=10).run)
    elapsed = time.perf_counter() - start

    assert elapsed >= 0.9, f"nine waits of 0.1 seconds, took {elapsed:.3f} s"
    assert elapsed < 1.0, f"no wait after the last repetition, took {elapsed:.3f} s"


def test_the_task_run_prints_what_the_client_prints() -> None:
    """the task run prints the client's lines: prepare, ten repetitions with blank lines, clean"""
    one_repetition = ["", "- in before() -", "Printing task.", "- in after() -", ""]

    assert by(repeated.print_ten_times_at_once) == [
        "*** Preparing printing! ***",
        *one_repetition * 10,
        "*** Cleaning printing environment. ***",
    ]


def test_the_order_of_the_steps() -> None:
    """the steps run in the order the template method fixes: prepare, then before, task, after,
    then clean
    """
    lines = [line for line in by(Scan(interval=0, repetition=2).run) if line.strip()]

    assert lines == [
        "*** in prepare() ***",
        "- in before() -", "I'm scanning!", "- in after() -",
        "- in before() -", "I'm scanning!", "- in after() -",
        "*** in clean() ***",
    ]


def test_a_stop_ends_the_repetitions_and_still_cleans_up() -> None:
    """a stop during the wait stops repeating, still cleans up, and stays set"""
    fax = Fax(interval=1, repetition=3)
    fax.stop.set()

    lines = by(fax.run)

    assert fax.stop.is_set()
    assert lines.count("I'm faxing!") == 1
    assert lines[-1] == "*** in clean() ***"


def test_a_failing_task_skips_clean() -> None:
    """as the exercise says: if _do_task raises an exception, _clean is never called"""

    class Failing(Task):
        def _do_task(self) -> None:
            raise RuntimeError("the device is off")

    def run_and_fail() -> None:
        with pytest.raises(RuntimeError, match="the device is off"):
            Failing(interval=0, repetition=3).run()

    lines = by(run_and_fail)

    assert "*** in prepare() ***" in lines
    assert "*** in clean() ***" not in lines


def test_the_kinds_of_method() -> None:
    """run is marked final, _do_task is the only abstract step, and the four hooks have a body"""
    assert getattr(Task.run, "__final__", False) is True
    assert Task.__abstractmethods__ == {"_do_task"}
    for hook in HOOKS:
        assert hook in vars(Task), hook
        assert hook not in Task.__abstractmethods__, hook
        assert hook.startswith("_"), hook


def test_which_hooks_each_task_overrides() -> None:
    """Print overrides _prepare and _clean; Fax and Scan write only _do_task"""
    assert methods_defined_in(Print) == {"_prepare", "_clean", "_do_task"}
    assert methods_defined_in(Fax) == {"_do_task"}
    assert methods_defined_in(Scan) == {"_do_task"}
