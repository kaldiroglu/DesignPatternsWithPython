*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Template Method — exporting a report

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main Template Method example. A reporting tool exports the same report as CSV, HTML or
Markdown. Every export must check the user's permission first and write an audit record
last. The auditors depend on it.

## The modules

| Module | What is in it |
|---|---|
| `domain.py` | `Sale`, `Report`, `User` and `Export` (frozen dataclasses), `ExportNotAllowedError`, `AuditLog`, the sample report with the users Deniz and Mert, `refusal()` and `listed()`. |
| `copies.py` | Stage one: `StandaloneCsvExport` and `StandaloneHtmlExport`, two copies of the whole algorithm. |
| `switching.py` | Stage two: `SwitchingExporter`, one class with a `match` on `Format` in each step that differs. |
| `base_class.py` | Stage three: `ExportSupport` with the shared steps, and `CsvExport` and `MarkdownExport`, which each write `export`. |
| `solution.py` | The pattern: `ReportExporter`, whose `export` is the template method, and the three formats. |

A `Report` is iterable: `for sale in report` gives its sales, and `len(report)` counts
them. An `AuditLog` is iterable too, and `len(audit)` counts its lines. Amounts are
`Decimal`.

![The three designs without the pattern](uml/Template%20Method%20-%20Export%20(Problem)%20-%20Class%20Diagram.png)

## The three designs without the pattern

| Stage | Classes | What it gets right | What it costs |
|---|---|---|---|
| one | `copies.StandaloneCsvExport`, `copies.StandaloneHtmlExport` | Simple | Each format copies the whole algorithm. |
| two | `switching.SwitchingExporter`, `switching.Format` | The algorithm is written once. | Every format is a case in this one class, in three `match` statements. |
| three | `base_class.ExportSupport`, `CsvExport`, `MarkdownExport` | Shared steps, and any team can add a format. | Each subclass writes the order of the steps. |

**Where stage three fails.** `MarkdownExport` was written later and never calls
`_record_audit`. It runs and makes a correct file, and its exports are missing from the
audit log. The steps were shared; the algorithm was not.

Every stage checks the permission correctly, so Mert is always refused and never audited.
Only the audit step is forgotten, in stage three.

## The pattern — `solution.py`

![The pattern](uml/Template%20Method%20-%20Export%20(Solution)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `ReportExporter` | AbstractClass | An `abc.ABC`. `export` is the template method. |
| `ReportExporter.export` | template method | Checks the permission, joins the header, the rows and the footer, names the file, writes the audit line. Marked `@final`. |
| `_header`, `_row`, `_extension` | primitive operations | `@abstractmethod`: every format must write them. |
| `_footer` | hook | Returns `""`. A format may override it. |
| `CsvExporter`, `HtmlExporter`, `MarkdownExporter` | ConcreteClass | Only the text of each format. `HtmlExporter` also uses the hook to close the table. |

**`@final` is a marker for type checkers.** `typing.final` tells a type checker to report
a subclass that overrides `export`. Python does not check it when the program runs: a test
shows that a subclass that overrides `export` can still be created. What Python does check
at run time is the abstract steps. A format that leaves out `_extension` raises
`TypeError` when it is created.

**The leading underscore.** `_header`, `_row`, `_extension` and `_footer` are for
subclasses to write and for `export` to call. The underscore says that clients do not
call them.

## One run per slide

The runner is `python -m dev.kaldiroglu.template_method <run-name>`.

| Run name | Function | What it prints |
|---|---|---|
| `export-problem-stage-one` | `copies.stage_one` | Mert is refused by both copies; then the audit log after Deniz's CSV and HTML exports: two lines |
| `export-problem-stage-two` | `switching.stage_two` | Mert is refused for CSV and HTML; then the same two audit lines |
| `export-problem-missing-audit` | `base_class.missing_audit` | The Markdown file; Mert refused; then an audit log with the CSV export only |
| `export-three-exports` | `solution.three_exports` | The CSV, HTML and Markdown files |
| `export-audit-logs` | `solution.audit_logs` | Stage three's audit log with one line, and the template method's with three |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/template_method/test_export_problem.py tests/template_method/test_export_solution.py

# the three designs, one slide at a time
uv run python -m dev.kaldiroglu.template_method export-problem-stage-one
uv run python -m dev.kaldiroglu.template_method export-problem-stage-two
uv run python -m dev.kaldiroglu.template_method export-problem-missing-audit

# the pattern
uv run python -m dev.kaldiroglu.template_method export-three-exports
uv run python -m dev.kaldiroglu.template_method export-audit-logs
```
