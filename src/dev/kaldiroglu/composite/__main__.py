"""The Composite runner: `python -m dev.kaldiroglu.composite <run-name>` runs one example.

With no name it lists every run. An unknown name prints the list and exits with status 2.

Each run prints what one slide shows.
"""

import sys
from collections.abc import Callable

from dev.kaldiroglu.composite.bom import naive_catalog, product_catalog
from dev.kaldiroglu.composite.file_system import disk_report
from dev.kaldiroglu.composite.gof import graphics, pc
from dev.kaldiroglu.composite.graphic import shapes
from dev.kaldiroglu.composite.hw import expression, org_chart, survey_form

RUNS: dict[str, Callable[[], None]] = {
    "bom-problem-right-answers": naive_catalog.right_answers,
    "bom-problem-repeated-walks": naive_catalog.repeated_walks,
    "bom-problem-list-entries": naive_catalog.list_entries_walked,
    "bom-problem-wheel-drift": naive_catalog.wheel_drift,
    "bom-problem-new-item": naive_catalog.new_item,
    "gof-graphics": graphics.draw_the_tree,
    "gof-equipment": pc.assemble_a_pc,
    "bom-product-structure": product_catalog.product_structure,
    "bom-roll-ups": product_catalog.roll_ups,
    "bom-sharing": product_catalog.sharing,
    "bom-engineering-change": product_catalog.engineering_change,
    "bom-shipping-estimate": product_catalog.shipping_for_any_component,
    "bom-new-item": product_catalog.new_item,
    "bom-acyclic": product_catalog.acyclic,
    "graphic-draw": shapes.draw,
    "graphic-shape-count": shapes.shape_count,
    "graphic-safety": shapes.safety,
    "file-system-six-questions": disk_report.six_questions,
    "file-system-disk-report": disk_report.disk_report_totals,
    "file-system-cache": disk_report.cache,
    "file-system-move": disk_report.move,
    "file-system-copy": disk_report.copy,
    "file-system-walk": disk_report.walk,
    "hw-org-chart": org_chart.two_managers,
    "hw-expression": expression.evaluate_the_tree,
    "hw-survey-form": survey_form.fill_in_the_form,
}
"""Every run, by the name given on the command line, in the order the course shows them."""


def _list_runs() -> None:
    print("Runs, one per line: python -m dev.kaldiroglu.composite <run-name>")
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
