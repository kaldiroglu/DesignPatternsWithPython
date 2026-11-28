"""GoF's clock timer (Design Patterns, pp. 293-303), before and after the pattern."""

import typing

from printed import by, tidy_code_of

from dev.kaldiroglu.observer.gof import problem, solution
from dev.kaldiroglu.observer.gof.solution import (
    AnalogClock,
    ClockTimer,
    DigitalClock,
    Observer,
    Subject,
)

TWO_TICKS = ["digital 00:00:01", "analog second hand at 6 degrees",
             "digital 00:00:02", "analog second hand at 12 degrees"]


def test_the_timer_draws_its_clocks() -> None:
    """before the pattern, the timer draws both of its clocks on every tick"""
    timer = problem.ClockTimer()
    timer.tick()
    timer.tick()

    assert timer.screen == TWO_TICKS


def test_the_clocks_draw_the_same_screen() -> None:
    """with the pattern, the clocks draw the same screen"""
    before = problem.ClockTimer()
    timer = ClockTimer()
    screen: list[str] = []
    DigitalClock(timer, screen)
    AnalogClock(timer, screen)

    for _ in range(3):
        before.tick()
        timer.tick()

    assert screen == before.screen


def test_closing_a_clock_detaches_it() -> None:
    """after the analog clock is closed, on the third tick only the digital clock draws"""
    timer = ClockTimer()
    screen: list[str] = []
    DigitalClock(timer, screen)
    analog = AnalogClock(timer, screen)
    assert timer.observer_count == 2

    timer.tick()
    timer.tick()
    analog.close()
    timer.tick()

    assert timer.observer_count == 1
    assert screen[-1] == "digital 00:00:03"
    assert len(screen) == 2 * 2 + 1


def test_the_pull_model() -> None:
    """the clocks pull the time: the timer passes only itself"""
    hints = typing.get_type_hints(Observer.update)
    assert hints == {"changed": Subject, "return": type(None)}
    assert isinstance(DigitalClock(ClockTimer(), []), Observer)
    assert Observer not in DigitalClock.__mro__

    timer = ClockTimer()
    for _ in range(1 * 3600 + 2 * 60 + 5):
        timer.tick()
    assert (timer.hour, timer.minute, timer.second) == (1, 2, 5)


def test_the_timer_knows_no_clock() -> None:
    """the timer knows nothing about clocks"""
    hints = set(typing.get_type_hints(ClockTimer).values())
    assert hints == {int, list[Observer]}
    for cls in ClockTimer.__mro__[:-1]:
        code = tidy_code_of(cls)
        for clock in (DigitalClock, AnalogClock):
            assert clock.__name__ not in code, (cls.__name__, clock.__name__)


# ------------------------------------------------------------------ the runs


def test_the_problem_run() -> None:
    """the gof-problem run prints two ticks of both clocks, drawn by the timer"""
    assert by(problem.two_ticks) == TWO_TICKS


def test_the_solution_run() -> None:
    """the gof-solution run prints two observers, three ticks with the analog clock closed
    after two, and one observer left
    """
    assert by(solution.three_ticks) == [
        "Observers: 2",
        *TWO_TICKS,
        "digital 00:00:03",
        "Observers after the analog clock is closed: 1",
    ]
