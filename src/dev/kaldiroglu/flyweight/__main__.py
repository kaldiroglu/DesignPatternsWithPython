"""The Flyweight runner: `python -m dev.kaldiroglu.flyweight <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.flyweight.book import correct, wrong
from dev.kaldiroglu.flyweight.forest import problem as forest_problem
from dev.kaldiroglu.flyweight.forest import solution as forest_solution
from dev.kaldiroglu.flyweight.gof import document
from dev.kaldiroglu.flyweight.hw import log, particles, tiles
from dev.kaldiroglu.flyweight.pool import connections
from dev.kaldiroglu.flyweight.quote import problem as quote_problem
from dev.kaldiroglu.flyweight.quote import solution as quote_solution

RUNS: dict[str, Callable[[], None]] = {
    "forest-problem": forest_problem.plant_the_forest,
    "gof-font-ranges": document.font_ranges,
    "gof-sharing-count": document.sharing_count,
    "forest": forest_solution.plant_the_forest,
    "book-wrong": wrong.print_the_book,
    "book-correct": correct.print_the_book,
    "quote-problem": quote_problem.a_morning_of_ticks,
    "quote": quote_solution.a_morning_of_ticks,
    "pool": connections.ten_requests,
    "hw-tiles": tiles.five_kinds_of_ground,
    "hw-log": log.three_call_sites,
    "hw-particles": particles.a_million_particles,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.flyweight <run-name>")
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
