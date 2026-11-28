"""The Template Method runner: `python -m dev.kaldiroglu.template_method <run-name>` runs one
example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows. `task` runs the client's print task with no wait
between repetitions, so it prints the same lines as the client without taking nine seconds.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.template_method.export import base_class, copies, solution, switching
from dev.kaldiroglu.template_method.gof import problem as gof_problem
from dev.kaldiroglu.template_method.gof import solution as gof_solution
from dev.kaldiroglu.template_method.hw import call_center, onboarding, record_file
from dev.kaldiroglu.template_method.task import repeated

RUNS: dict[str, Callable[[], None]] = {
    "export-problem-stage-one": copies.stage_one,
    "export-problem-stage-two": switching.stage_two,
    "export-problem-missing-audit": base_class.missing_audit,
    "export-three-exports": solution.three_exports,
    "export-audit-logs": solution.audit_logs,
    "gof-problem": gof_problem.open_two_files,
    "gof-solution": gof_solution.open_two_files,
    "task": repeated.print_ten_times_at_once,
    "hw-callcenter": call_center.import_three_call_centers,
    "hw-onboarding": onboarding.two_first_days,
    "hw-recordfile": record_file.read_two_files,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.template_method <run-name>")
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
