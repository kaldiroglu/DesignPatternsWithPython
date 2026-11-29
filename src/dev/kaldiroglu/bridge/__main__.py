"""The Bridge runner: `python -m dev.kaldiroglu.bridge <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.bridge.basic import problem as basic_problem
from dev.kaldiroglu.bridge.basic import pattern as basic_pattern
from dev.kaldiroglu.bridge.file import class_per_pair as files_class_per_pair
from dev.kaldiroglu.bridge.file import inherited_store
from dev.kaldiroglu.bridge.file import solution as files_solution
from dev.kaldiroglu.bridge.file import switching as files_switching
from dev.kaldiroglu.bridge.gof import problem as window_problem
from dev.kaldiroglu.bridge.gof import solution as window_solution
from dev.kaldiroglu.bridge.hw import payment_desk, route_planner, statement_run
from dev.kaldiroglu.bridge.notifications import (
    class_per_pair,
    classic,
    factory,
    inherited_channel,
    shared,
    switching,
)
from dev.kaldiroglu.bridge.shape import problem as shape_problem
from dev.kaldiroglu.bridge.shape import solution as shape_solution
from dev.kaldiroglu.bridge.violation import override

RUNS: dict[str, Callable[[], None]] = {
    "violation": override.broken_promise,
    "basic-problem": basic_problem.every_combination,
    "basic-solution": basic_pattern.every_combination,
    "notifications-problem-stage-one": switching.stage_one,
    "notifications-problem-forgotten-rule": switching.forgotten_rule,
    "notifications-problem-stage-two": class_per_pair.stage_two,
    "notifications-problem-stage-three": inherited_channel.stage_three,
    "notifications-combinations": classic.combinations,
    "notifications-channel-rules": classic.channel_rules,
    "notifications-swap": classic.swap,
    "notifications-factory-preference": factory.preference,
    "notifications-factory-kind-and-channel": factory.kind_and_channel,
    "notifications-factory-re-route": factory.re_route,
    "notifications-shared": shared.one_shared_channel,
    "shape-problem": shape_problem.every_shape,
    "shape-solution": shape_solution.one_circle_two_devices,
    "window-problem": window_problem.platform_as_superclass,
    "window-solution": window_solution.platform_behind_an_implementor,
    "files-problem-stage-one": files_switching.stage_one,
    "files-problem-stage-two": files_class_per_pair.stage_two,
    "files-problem-stage-three": inherited_store.stage_three,
    "files-combinations": files_solution.combinations,
    "files-swap": files_solution.swap,
    "hw-statement-run": statement_run.one_invoice_three_media,
    "hw-payment-desk": payment_desk.one_rule_three_providers,
    "hw-route-planner": route_planner.change_provider,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.bridge <run-name>")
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
