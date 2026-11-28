"""The State runner: `python -m dev.kaldiroglu.state <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.state.door import pattern1, pattern2
from dev.kaldiroglu.state.door import problem as door_problem
from dev.kaldiroglu.state.gof import problem as gof_problem
from dev.kaldiroglu.state.gof import solution as gof_solution
from dev.kaldiroglu.state.hw import air_conditioner, document, vending
from dev.kaldiroglu.state.order import enum_states, flags, solution, switching, transition_table
from dev.kaldiroglu.state.person import emotions

RUNS: dict[str, Callable[[], None]] = {
    "order-problem-stage-one": flags.stage_one,
    "order-problem-stage-two": switching.stage_two,
    "order-problem-stage-three": enum_states.stage_three,
    "order-problem-second-shipment": enum_states.second_shipment,
    "order-second-shipment": solution.second_shipment,
    "order-side-by-side": solution.side_by_side,
    "order-refused-request": solution.refused_request,
    "order-transition-table": transition_table.transition_table,
    "gof-problem": gof_problem.five_requests,
    "gof-solution": gof_solution.five_requests,
    "gof": gof_solution.both_logs,
    "door-problem": door_problem.open_and_close,
    "door-pattern1": pattern1.open_and_close,
    "door-pattern2": pattern2.open_and_close,
    "person": emotions.happy_then_sad,
    "hw-airconditioner": air_conditioner.warm_room,
    "hw-document": document.review,
    "hw-vending": vending.one_drink,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.state <run-name>")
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
