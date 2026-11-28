"""The Visitor runner: `python -m dev.kaldiroglu.visitor <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows. `file-problem`, `file-solution` and `factory` choose
at random, so what they print changes from run to run.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.visitor.checkout import dispatch, matching, methods, solution, type_tests
from dev.kaldiroglu.visitor.factory import company
from dev.kaldiroglu.visitor.file import problem as file_problem
from dev.kaldiroglu.visitor.file import solution as file_solution
from dev.kaldiroglu.visitor.gof import problem as gof_problem
from dev.kaldiroglu.visitor.gof import solution as gof_solution
from dev.kaldiroglu.visitor.hw import account_print, expression, file_tree
from dev.kaldiroglu.visitor.interpreter import rules

RUNS: dict[str, Callable[[], None]] = {
    "checkout-problem-stage-one": methods.stage_one,
    "checkout-problem-stage-two": dispatch.stage_two,
    "checkout-problem-stage-three": type_tests.stage_three,
    "checkout-problem-gift-card": type_tests.gift_card,
    "checkout": solution.visitors,
    "checkout-match": matching.tax_by_match,
    "gof-problem": gof_problem.every_job_in_every_node,
    "gof-solution": gof_solution.three_visitors,
    "file-problem": file_problem.three_files,
    "file-solution": file_solution.three_files,
    "file-access": file_solution.access,
    "factory": company.health_check,
    "interpreter": rules.four_products,
    "hw-accountprint": account_print.text_then_html,
    "hw-filetree": file_tree.listing_and_size,
    "hw-expression": expression.three_visitors,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.visitor <run-name>")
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
