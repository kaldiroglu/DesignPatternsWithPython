"""The Strategy runner: `python -m dev.kaldiroglu.strategy <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Most runs print what one slide shows. Two are only in this runner: `gof` sets GoF's
compositors side by side with the composition that breaks its own lines, and `sorting` sets
the one-class sorter beside the context in one table.
"""

import random
import sys
from collections.abc import Callable

from dev.kaldiroglu.strategy.freight import solution as freight
from dev.kaldiroglu.strategy.gof import common as gof_common
from dev.kaldiroglu.strategy.gof import problem as gof_problem
from dev.kaldiroglu.strategy.gof import solution as gof_solution
from dev.kaldiroglu.strategy.hw import late_fee, seating, validation
from dev.kaldiroglu.strategy.pricing import enum_switch, solution, strings, subclasses
from dev.kaldiroglu.strategy.sorting import problem as sorting_problem
from dev.kaldiroglu.strategy.sorting import solution as sorting_solution


def compositors() -> None:
    """GoF's three compositors on one paragraph, and the composition without the pattern."""
    measure = gof_common.MEASURE
    words = [gof_common.Component.word(word) for word in gof_common.PARAGRAPH.split(" ")]

    def document_with(compositor: gof_solution.Compositor) -> gof_solution.Composition:
        return gof_solution.Composition(measure, compositor, list(words))

    print(f"GoF's motivation sentence, in a {measure}-column measure.")
    for compositor in [gof_solution.SimpleCompositor(), gof_solution.TeXCompositor()]:
        layout = document_with(compositor).repair()
        print(f"\n{compositor.name}: {len(layout)} lines, worst gap {layout.worst_slack}")
        for line in layout.render():
            print(f"  |{line:<{measure}}|")

    rows = document_with(gof_solution.ArrayCompositor(6)).repair()
    print(f"\nArrayCompositor(6): {len(rows.lines[0])} to the first row, "
          f"{rows.width_of(0)} wide in a {measure}-column measure")

    document = document_with(gof_solution.SimpleCompositor())
    document.compositor = gof_solution.TeXCompositor()
    print(f"\nThe same document, compositor replaced: now {document.compositor.name}")

    def same(naive_quality: bool, compositor: gof_solution.Compositor) -> str:
        naive = gof_problem.Composition(words, measure, naive_quality).repair().render()
        return "identical" if naive == document_with(compositor).repair().render() else "DIFFERENT"

    print("The naive Composition lays the paragraph out the same way: "
          f"fast {same(False, gof_solution.SimpleCompositor())}, "
          f"quality {same(True, gof_solution.TeXCompositor())}")


def sorters() -> None:
    """The one-class sorter and the context, side by side at four list sizes."""
    naive = sorting_problem.Sorter()
    context = sorting_solution.SortingContext()

    print("size        naive        context      sorted")
    for size in [10, 99, 100, 5_000]:
        generator = random.Random(42)  # fixed seed: the same list every run
        a = [generator.random() * 1000 for _ in range(size)]
        b = list(a)
        naive.sort(a)
        context.sort(b)
        in_order = a == b and all(x <= y for x, y in zip(a, a[1:]))
        print(f"{size:<11} {naive.last_used:<12} {context.last_used:<12} {in_order}")

    print(f"\nThresholds: bubble below {context.BUBBLE_LIMIT}, "
          f"the library from {context.QUICK_LIMIT}.")
    print("For a billion elements, without allocating them: "
          f"{context.sorter_for(1_000_000_000).name}")


RUNS: dict[str, Callable[[], None]] = {
    "gof": compositors,
    "gof-layout": gof_common.show_layout,
    "gof-problem": gof_problem.break_with_a_flag,
    "gof-solution": gof_solution.break_with_three_compositors,
    "pricing-problem-stage-one": strings.stage_one,
    "pricing-problem-stage-two": enum_switch.stage_two,
    "pricing-problem-stage-three": subclasses.stage_three,
    "pricing-problem-best-campaign": subclasses.best_campaign,
    "pricing-quote-all": solution.quote_all,
    "pricing-best-rule": solution.best_rule,
    "pricing-change-rule": solution.change_rule,
    "sorting": sorters,
    "sorting-problem": sorting_problem.sort_three_sizes,
    "sorting-pattern": sorting_solution.sort_three_sizes,
    "freight": freight.quote_two_parcels,
    "hw-seating": seating.seat_a_party,
    "hw-latefee": late_fee.charge_a_late_book,
    "hw-validation": validation.check_passphrases,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.strategy <run-name>")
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
