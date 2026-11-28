"""The Observer runner: `python -m dev.kaldiroglu.observer <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.observer.gof import problem as gof_problem
from dev.kaldiroglu.observer.gof import solution as gof_solution
from dev.kaldiroglu.observer.hw import account_log, auction, inbox
from dev.kaldiroglu.observer.payment import invoice
from dev.kaldiroglu.observer.price import change_only, direct, polling, solution
from dev.kaldiroglu.observer.publisher import magazines

RUNS: dict[str, Callable[[], None]] = {
    "price-problem-stage-one": direct.stage_one,
    "price-problem-stage-two": polling.stage_two,
    "price-problem-stage-three": change_only.stage_three,
    "price-problem-fast-spike": change_only.fast_spike,
    "price-listeners": solution.listeners,
    "price-two-ways": solution.two_ways,
    "gof-problem": gof_problem.two_ticks,
    "gof-solution": gof_solution.three_ticks,
    "publisher": magazines.new_newsweek,
    "payment": invoice.two_payments,
    "hw-accountlog": account_log.two_changes,
    "hw-auction": auction.three_bids,
    "hw-inbox": inbox.three_views,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.observer <run-name>")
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
