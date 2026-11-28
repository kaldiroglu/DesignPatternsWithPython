"""The Iterator runner: `python -m dev.kaldiroglu.iterator <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows. `orgchart-iterator-classes` walks the org chart with
the two iterator classes, and says that they give the same orders as the generators.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.iterator.file_system import storage
from dev.kaldiroglu.iterator.gof import problem as gof_problem
from dev.kaldiroglu.iterator.gof import solution as gof_solution
from dev.kaldiroglu.iterator.gof import traverser
from dev.kaldiroglu.iterator.hw import bom, business_days, paging
from dev.kaldiroglu.iterator.orgchart import (
    callback,
    copying,
    iterator_classes,
    open_lists,
    solution,
)
from dev.kaldiroglu.iterator.robust import walk

RUNS: dict[str, Callable[[], None]] = {
    "orgchart-problem-stage-one": open_lists.stage_one,
    "orgchart-problem-stage-two": copying.stage_two,
    "orgchart-problem-stage-three": callback.stage_three,
    "orgchart-problem-change-report": callback.change_report,
    "orgchart-two-orders": solution.two_orders,
    "orgchart-change-report": solution.change_report,
    "orgchart-iterator-classes": iterator_classes.walk_with_classes,
    "gof-problem": gof_problem.pair_everyone,
    "gof-two-iterators": gof_solution.two_iterators,
    "gof-polymorphic-iteration": gof_solution.polymorphic_iteration,
    "gof-internal-iterator": traverser.internal_iterator,
    "robust": walk.change_during_the_walk,
    "filesystem": storage.list_two_directories,
    "hw-bom": bom.parts_of_a_bicycle,
    "hw-calendar": business_days.one_week,
    "hw-paging": paging.stop_early,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.iterator <run-name>")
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
