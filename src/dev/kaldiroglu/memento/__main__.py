"""The Memento runner: `python -m dev.kaldiroglu.memento <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.memento.game import copy_fix, copying, history, setters, solution
from dev.kaldiroglu.memento.gof import problem as gof_problem
from dev.kaldiroglu.memento.gof import solution as gof_solution
from dev.kaldiroglu.memento.gui import window
from dev.kaldiroglu.memento.hw import editor, incremental, rollback

RUNS: dict[str, Callable[[], None]] = {
    "game-problem-setters": setters.stage_one,
    "game-problem-history": history.stage_two,
    "game-problem-copy": copying.stage_three,
    "game-problem-copy-fix": copy_fix.quick_fix,
    "game-problem-copy-read-the-save": copying.read_the_save,
    "game": solution.three_ways,
    "gof-problem": gof_problem.undo_by_moving_back,
    "gof-solution": gof_solution.undo_with_a_memento,
    "gui": window.move_and_undo,
    "hw-editor": editor.two_words,
    "hw-rollback": rollback.two_batches,
    "hw-incremental": incremental.two_cells,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.memento <run-name>")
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
