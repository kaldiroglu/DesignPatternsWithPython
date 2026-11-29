"""The Facade runner: `python -m dev.kaldiroglu.facade <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.facade.gof import clients
from dev.kaldiroglu.facade.hw import checkout, reporting, transcode
from dev.kaldiroglu.facade.logging_facade import application, rebind
from dev.kaldiroglu.facade.notification import problem, solution1, solution2

RUNS: dict[str, Callable[[], None]] = {
    "notification-problem": problem.confirm_an_order,
    "gof-compile": clients.compile_source,
    "gof-compile-risc": clients.compile_for_risc,
    "notification": solution1.confirm_an_order,
    "notification-channels": solution2.three_clients,
    "logging-console": application.log_with_the_default_engine,
    "logging-rebind": rebind.rebind_to_the_standard_module,
    "hw-checkout": checkout.three_orders,
    "hw-reporting": reporting.two_facades,
    "hw-transcode": transcode.one_call,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.facade <run-name>")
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
