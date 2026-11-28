"""The Mediator runner: `python -m dev.kaldiroglu.mediator <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.mediator.chat import bus, direct, directory, solution
from dev.kaldiroglu.mediator.gof import problem as gof_problem
from dev.kaldiroglu.mediator.gof import solution as gof_solution
from dev.kaldiroglu.mediator.hw import air_traffic, bank_queue, booking_form
from dev.kaldiroglu.mediator.traffic import junction

RUNS: dict[str, Callable[[], None]] = {
    "chat-problem-direct": direct.stage_one,
    "chat-problem-directory": directory.stage_two,
    "chat-problem-bus": bus.stage_three,
    "chat-room": solution.chat_room,
    "chat-references": solution.references,
    "chat-two-ways": solution.two_ways,
    "gof-problem": gof_problem.font_dialog,
    "gof-solution": gof_solution.font_dialog_director,
    "traffic": junction.five_cars,
    "hw-bankqueue": bank_queue.two_tellers,
    "hw-airtraffic": air_traffic.three_aircraft,
    "hw-bookingform": booking_form.six_people,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.mediator <run-name>")
    width = max(map(len, RUNS))
    for name, run in RUNS.items():
        summary = (run.__doc__ or "").strip().splitlines()[0]
        print(f"  {name:<{width}} {summary}")


def main(arguments: list[str] | None = None) -> int:
    """Runs the example the first argument names, and returns the exit status."""
    arguments = sys.argv[1:] if arguments is None else arguments
    if not arguments:
        _list_runs()
        return 0
    name = arguments[0].lower()
    if name not in RUNS:
        print(f"unknown run '{name}'")
        _list_runs()
        return 2
    RUNS[name]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
