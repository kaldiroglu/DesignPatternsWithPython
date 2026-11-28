"""The Chain of Responsibility runner: `python -m dev.kaldiroglu.chain_of_responsibility
<run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.chain_of_responsibility.call_center import desks
from dev.kaldiroglu.chain_of_responsibility.expense import (
    approver_chain,
    limit_table,
    list_chain,
    one_method,
    skipping_table,
    solution,
)
from dev.kaldiroglu.chain_of_responsibility.gof import parent
from dev.kaldiroglu.chain_of_responsibility.gof import problem as gof_problem
from dev.kaldiroglu.chain_of_responsibility.gof import solution as gof_solution
from dev.kaldiroglu.chain_of_responsibility.hw import cash_dispenser, maintenance, middleware

RUNS: dict[str, Callable[[], None]] = {
    "expense-problem-stage-one": one_method.stage_one,
    "expense-problem-stage-two": approver_chain.stage_two,
    "expense-problem-stage-three": limit_table.stage_three,
    "expense-problem-skipping-table": skipping_table.skipping_table,
    "expense-six-expenses": solution.six_expenses_everywhere,
    "expense-audit-log": solution.audit_log,
    "expense-list-chain": list_chain.list_chain,
    "gof-problem": gof_problem.help_desk,
    "gof-solution": gof_solution.help_chain,
    "gof-parent": parent.buttons_and_paths,
    "callcenter": desks.call_center,
    "callcenter-vip-first": desks.vip_first,
    "hw-maintenance": maintenance.five_requests,
    "hw-middleware": middleware.three_requests,
    "hw-cashdispenser": cash_dispenser.three_amounts,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.chain_of_responsibility <run-name>")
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
