"""The Decorator runner: `python -m dev.kaldiroglu.decorator <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.decorator.gof import (
    both,
    stream_problem,
    stream_solution,
    visual_problem,
    visual_solution,
)
from dev.kaldiroglu.decorator.hw import fee_engine, invoice_pipeline, power_ups
from dev.kaldiroglu.decorator.middleware import (
    classic,
    copy_paste,
    every_design,
    flags,
    fluent,
    functional,
    ordering,
    subclasses,
)
from dev.kaldiroglu.decorator.stdlib_io import invoice
from dev.kaldiroglu.decorator.toast import problem as toast_problem
from dev.kaldiroglu.decorator.toast import solution as toast_solution

RUNS: dict[str, Callable[[], None]] = {
    "middleware-problem-copy-paste": copy_paste.copy_paste,
    "middleware-problem-flags": flags.flags,
    "middleware-problem-flags-rate-limit": flags.flags_rate_limit,
    "middleware-problem-subclasses": subclasses.subclass_chain,
    "middleware-classic": classic.classic_chain,
    "middleware-ordering-logging": ordering.logging_order,
    "middleware-ordering-timing": ordering.timing_order,
    "middleware-ordering-cache-retry": ordering.cache_retry_order,
    "middleware-rate-limit": ordering.rate_limit_placement,
    "middleware-vendor": classic.vendor_feed,
    "middleware-functional": functional.functional_chain,
    "middleware-fluent": fluent.fluent_chain,
    "middleware-every-design": every_design.every_design,
    "toast-problem-menu": toast_problem.show_menu,
    "toast-problem-cannot-sell": toast_problem.cannot_sell,
    "toast-problem-combinations": toast_problem.count_combinations,
    "toast-step-by-step": toast_solution.step_by_step,
    "toast-one-expression": toast_solution.one_expression,
    "toast-double-cheese": toast_solution.double_cheese,
    "toast-promotion-position": toast_solution.promotion_position,
    "toast-all-four": toast_solution.all_four,
    "gof-visual-problem": visual_problem.one_subclass_per_combination,
    "gof-visual": visual_solution.two_decorators,
    "gof-visual-both": visual_solution.both_designs,
    "gof-stream-problem": stream_problem.one_subclass_per_pair,
    "gof-stream": stream_solution.two_decorators_over_any_destination,
    "gof-stream-sample-code": stream_solution.client_chain,
    "gof-stream-both": stream_solution.both_designs,
    "gof": both.both_examples,
    "io": invoice.two_stacks,
    "hw-invoice-pipeline": invoice_pipeline.two_orders,
    "hw-fee-engine": fee_engine.two_kinds_of_discount,
    "hw-power-ups": power_ups.grant_and_revoke,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.decorator <run-name>")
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
