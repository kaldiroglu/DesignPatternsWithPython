"""The report exporters with a template method, and the audit logs the runs print."""

import inspect
from decimal import Decimal

import pytest
from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.template_method.export import solution
from dev.kaldiroglu.template_method.export.domain import (
    AuditLog,
    Export,
    ExportNotAllowedError,
    Report,
    Sale,
    User,
)
from dev.kaldiroglu.template_method.export.solution import (
    CsvExporter,
    HtmlExporter,
    MarkdownExporter,
    ReportExporter,
)

REPORT = Report("sales-october", (Sale("Ayse", Decimal(1200)), Sale("Deniz", Decimal(800))))
DENIZ = User("Deniz", may_export=True)
GUEST = User("Guest", may_export=False)

CSV = "customer,amount\nAyse,1200\nDeniz,800\n"
HTML = ("<table>\n<tr><th>customer</th><th>amount</th></tr>\n"
        "<tr><td>Ayse</td><td>1200</td></tr>\n<tr><td>Deniz</td><td>800</td></tr>\n</table>\n")
MARKDOWN = "| customer | amount |\n|---|---|\n| Ayse | 1200 |\n| Deniz | 800 |\n"

FORMATS = [CsvExporter, HtmlExporter, MarkdownExporter]


def methods_defined_in(cls: type) -> set[str]:
    """The names of the methods the class itself defines, without the double-underscore ones."""
    return {name for name, member in vars(cls).items()
            if inspect.isfunction(member) and not name.startswith("__")}


def test_every_export_is_audited() -> None:
    """the promise kept: three exports, three lines in the audit log"""
    audit = AuditLog()

    csv = CsvExporter(audit).export(DENIZ, REPORT)
    html = HtmlExporter(audit).export(DENIZ, REPORT)
    markdown = MarkdownExporter(audit).export(DENIZ, REPORT)

    assert csv == Export("sales-october.csv", CSV)
    assert html == Export("sales-october.html", HTML)
    assert markdown == Export("sales-october.md", MARKDOWN)
    assert len(audit) == 3
    assert list(audit) == ["Deniz exported sales-october.csv (2 rows)",
                           "Deniz exported sales-october.html (2 rows)",
                           "Deniz exported sales-october.md (2 rows)"]


def test_the_three_exports_run() -> None:
    """the three-exports run prints the CSV, HTML and Markdown files"""
    assert by(solution.three_exports) == [
        "--- sales-october.csv",
        "customer,amount",
        "Ayse,1200",
        "Deniz,800",
        "--- sales-october.html",
        "<table>",
        "<tr><th>customer</th><th>amount</th></tr>",
        "<tr><td>Ayse</td><td>1200</td></tr>",
        "<tr><td>Deniz</td><td>800</td></tr>",
        "</table>",
        "--- sales-october.md",
        "| customer | amount |",
        "|---|---|",
        "| Ayse | 1200 |",
        "| Deniz | 800 |",
    ]


def test_the_audit_logs_run() -> None:
    """the audit-logs run prints stage three's log with 1 line and the template method's with 3"""
    assert by(solution.audit_logs) == [
        "Stage three, two exports, audit log: [Deniz exported sales-october.csv (2 rows)]",
        "Template method, three exports, audit log: [Deniz exported sales-october.csv (2 rows), "
        "Deniz exported sales-october.html (2 rows), Deniz exported sales-october.md (2 rows)]",
    ]


def test_permission_comes_first() -> None:
    """a user who may not export gets an exception from every format, and nothing is audited"""
    audit = AuditLog()

    for exporter in (CsvExporter(audit), HtmlExporter(audit), MarkdownExporter(audit)):
        with pytest.raises(ExportNotAllowedError):
            exporter.export(GUEST, REPORT)
    assert list(audit) == []


def test_the_template_method_is_final() -> None:
    """export is marked final, and no subclass defines one"""
    assert getattr(ReportExporter.export, "__final__", False) is True
    for exporter in FORMATS:
        assert "export" not in vars(exporter), exporter.__name__


def test_final_is_checked_by_type_checkers_only() -> None:
    """Python itself does not stop a subclass that overrides export: the marker is for tools"""

    class Overrides(CsvExporter):
        def export(self, user: User, report: Report) -> Export:  # type: ignore[misc]
            return Export("skipped.csv", "")

    audit = AuditLog()
    Overrides(audit).export(DENIZ, REPORT)

    assert list(audit) == []


def test_abstract_steps_and_one_hook() -> None:
    """_header, _row and _extension are abstract; _footer is a hook that returns ''"""
    assert ReportExporter.__abstractmethods__ == {"_header", "_row", "_extension"}
    assert all(step.startswith("_") for step in ReportExporter.__abstractmethods__)
    assert "_footer" in vars(ReportExporter)
    assert "_footer" not in ReportExporter.__abstractmethods__

    class NoFooter(ReportExporter):
        """A format that does not override the hook adds nothing after its rows."""

        def _header(self) -> str:
            return "H\n"

        def _row(self, sale: Sale) -> str:
            return f"{sale.customer}\n"

        def _extension(self) -> str:
            return ".txt"

    assert NoFooter(AuditLog()).export(DENIZ, REPORT).content == "H\nAyse\nDeniz\n"


def test_a_format_without_a_step_cannot_be_created() -> None:
    """a subclass that leaves out a primitive operation raises TypeError when it is created"""

    class NoExtension(ReportExporter):
        def _header(self) -> str:
            return "H\n"

        def _row(self, sale: Sale) -> str:
            return f"{sale.customer}\n"

    with pytest.raises(TypeError, match="_extension"):
        NoExtension(AuditLog())  # type: ignore[abstract]


def test_subclasses_write_only_the_text() -> None:
    """subclasses write only the text: three short methods, and HTML also uses the hook"""
    three_steps = {"_header", "_row", "_extension"}

    assert methods_defined_in(CsvExporter) == three_steps
    assert methods_defined_in(MarkdownExporter) == three_steps
    assert methods_defined_in(HtmlExporter) == three_steps | {"_footer"}


@pytest.mark.parametrize("exporter", FORMATS)
def test_subclasses_never_mention_permission_or_audit(exporter: type) -> None:
    """no subclass mentions the permission check or the audit log"""
    code = tidy_code_of(exporter)

    assert count_of(code, "may_export") == 0
    assert count_of(code, "audit.record") == 0
