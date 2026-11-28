"""The Adapter runner: `python -m dev.kaldiroglu.adapter <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.adapter.electricity import (
    class_adapter,
    domain,
    pluggable_abstract,
    pluggable_delegate,
    pluggable_functions,
    power_adapter1,
    power_adapter2,
    problem1,
    problem2,
    two_way,
)
from dev.kaldiroglu.adapter.gof import editor, pluggable
from dev.kaldiroglu.adapter.hw import iteration, payments, telemetry

RUNS: dict[str, Callable[[], None]] = {
    "electricity-domain-tr": domain.turkish_side,
    "electricity-domain-us": domain.us_side,
    "electricity-problem1": problem1.both_sockets,
    "electricity-problem2": problem2.both_sockets,
    "electricity-power-adapter1": power_adapter1.shaver_on_a_us_socket,
    "electricity-power-adapter2": power_adapter2.two_appliances_on_a_us_socket,
    "electricity-two-way-adapter": two_way.both_ways,
    "electricity-class-adapter": class_adapter.both_roles,
    "pluggable-abstract-operations": pluggable_abstract.iron_on_two_sockets,
    "pluggable-delegate-object": pluggable_delegate.iron_on_two_sockets,
    "pluggable-parameterized": pluggable_functions.shaver_on_two_sockets,
    "pluggable-parameterized-demo": pluggable_functions.three_sockets,
    "gof-demo": editor.drawing_editor,
    "gof-pluggable": pluggable.two_adaptees,
    "hw-payments": payments.three_charges,
    "hw-iteration": iteration.read_a_cursor,
    "hw-telemetry": telemetry.two_instruments,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.adapter <run-name>")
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
