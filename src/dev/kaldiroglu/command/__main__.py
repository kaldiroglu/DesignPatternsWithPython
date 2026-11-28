"""The Command runner: `python -m dev.kaldiroglu.command <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows. The `-functions` runs build the same requests from
functions instead of command classes, and print the same lines.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.command.ac import functions as ac_functions
from dev.kaldiroglu.command.ac import solution as ac_solution
from dev.kaldiroglu.command.account import functions as account_functions
from dev.kaldiroglu.command.account import history, last_move, solution, standing_orders, teller
from dev.kaldiroglu.command.gof import common as gof_common
from dev.kaldiroglu.command.gof import problem as gof_problem
from dev.kaldiroglu.command.gof import solution as gof_solution
from dev.kaldiroglu.command.hw import kitchen, macro, remote
from dev.kaldiroglu.command.lender import functions as lender_functions
from dev.kaldiroglu.command.lender import pattern, problem1, problem2

RUNS: dict[str, Callable[[], None]] = {
    "account-problem-stage-one": last_move.stage_one,
    "account-problem-stage-two": history.stage_two,
    "account-problem-transfer-undo": teller.transfer_undo,
    "account-transfer": solution.transfer_and_undo,
    "account-close-out": solution.close_out_and_undo,
    "account-standing-orders": standing_orders.run_standing_orders,
    "account-functions-transfer": account_functions.transfer_and_undo,
    "account-functions-close-out": account_functions.close_out_and_undo,
    "account-functions-standing-orders": account_functions.run_standing_orders,
    "gof": gof_common.show_receivers,
    "gof-problem": gof_problem.click_three_labels,
    "gof-paste-command": gof_solution.paste_command,
    "gof-three-commands": gof_solution.three_commands,
    "gof-simple-command": gof_solution.simple_command,
    "lender-problem1": problem1.lend_once,
    "lender-problem2": problem2.lend_twice,
    "lender-pattern": pattern.lend_to_commands,
    "lender-functions": lender_functions.lend_to_functions,
    "ac": ac_solution.one_day,
    "ac-functions": ac_functions.one_day,
    "hw-remote": remote.undo_what_was_there,
    "hw-kitchen": kitchen.cancel_while_waiting,
    "hw-macro": macro.record_and_replay,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.command <run-name>")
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
