"""The three designs without the pattern, and the Markdown export that skips the audit."""

from decimal import Decimal

import pytest
from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.template_method.export import base_class, copies, switching
from dev.kaldiroglu.template_method.export.base_class import CsvExport, MarkdownExport
from dev.kaldiroglu.template_method.export.copies import StandaloneCsvExport, StandaloneHtmlExport
from dev.kaldiroglu.template_method.export.domain import (
    AuditLog,
    Export,
    ExportNotAllowedError,
    Report,
    Sale,
    User,
)
from dev.kaldiroglu.template_method.export.switching import Format, SwitchingExporter

REPORT = Report("sales-october", (Sale("Ayse", Decimal(1200)), Sale("Deniz", Decimal(800))))
DENIZ = User("Deniz", may_export=True)
GUEST = User("Guest", may_export=False)

CSV = "customer,amount\nAyse,1200\nDeniz,800\n"
HTML = ("<table>\n<tr><th>customer</th><th>amount</th></tr>\n"
        "<tr><td>Ayse</td><td>1200</td></tr>\n<tr><td>Deniz</td><td>800</td></tr>\n</table>\n")
MARKDOWN = "| customer | amount |\n|---|---|\n| Ayse | 1200 |\n| Deniz | 800 |\n"


# ------------------------------------------------------------------ stage one


def test_stage_one_works() -> None:
    """stage one works: the CSV and HTML files are right, and the audit log has both exports"""
    audit = AuditLog()

    csv = StandaloneCsvExport(audit).export(DENIZ, REPORT)
    html = StandaloneHtmlExport(audit).export(DENIZ, REPORT)

    assert csv == Export("sales-october.csv", CSV)
    assert html == Export("sales-october.html", HTML)
    assert list(audit) == ["Deniz exported sales-october.csv (2 rows)",
                           "Deniz exported sales-october.html (2 rows)"]


@pytest.mark.parametrize("copy", [StandaloneCsvExport, StandaloneHtmlExport])
def test_stage_one_copies_the_shared_steps(copy: type) -> None:
    """stage one: the permission check and the audit line are written again in every copy"""
    code = tidy_code_of(copy)

    assert count_of(code, "user.may_export") == 1
    assert count_of(code, "_audit.record(") == 1


# ------------------------------------------------------------------ stage two


def test_stage_two_works() -> None:
    """stage two: one class makes both formats, permission first and audit last"""
    audit = AuditLog()
    exporter = SwitchingExporter(audit)

    assert exporter.export(DENIZ, REPORT, Format.CSV) == Export("sales-october.csv", CSV)
    assert exporter.export(DENIZ, REPORT, Format.HTML) == Export("sales-october.html", HTML)
    assert len(audit) == 2


def test_stage_two_has_three_matches() -> None:
    """stage two: every format is a case in this class, in three match statements"""
    code = tidy_code_of(SwitchingExporter)

    assert count_of(code, "match file_format:") == 3
    assert count_of(code, "case Format.") == 3 * len(Format), (
        "each format is a case in all three match statements")


# ------------------------------------------------------------------ stage three


def test_markdown_makes_a_correct_file() -> None:
    """stage three: the Markdown export makes a correct file and checks the permission"""
    audit = AuditLog()

    assert MarkdownExport(audit).export(DENIZ, REPORT) == Export("sales-october.md", MARKDOWN)
    with pytest.raises(ExportNotAllowedError):
        MarkdownExport(audit).export(GUEST, REPORT)


def test_the_markdown_export_is_missing_from_the_audit() -> None:
    """after a CSV and a Markdown export, the audit log has one line, the CSV one"""
    audit = AuditLog()

    CsvExport(audit).export(DENIZ, REPORT)
    MarkdownExport(audit).export(DENIZ, REPORT)

    assert len(audit) == 1
    assert list(audit) == ["Deniz exported sales-october.csv (2 rows)"]


def test_markdown_export_never_calls_record_audit() -> None:
    """stage three: MarkdownExport never calls _record_audit, and CsvExport does"""
    assert count_of(tidy_code_of(MarkdownExport), "_record_audit(") == 0
    assert count_of(tidy_code_of(CsvExport), "_record_audit(") == 1


def test_a_refused_export_is_not_audited() -> None:
    """a user who may not export gets an exception, and nothing reaches the audit log"""
    audit = AuditLog()

    with pytest.raises(ExportNotAllowedError, match="Guest may not export reports"):
        StandaloneCsvExport(audit).export(GUEST, REPORT)
    with pytest.raises(ExportNotAllowedError):
        StandaloneHtmlExport(audit).export(GUEST, REPORT)
    with pytest.raises(ExportNotAllowedError):
        SwitchingExporter(audit).export(GUEST, REPORT, Format.CSV)
    with pytest.raises(ExportNotAllowedError):
        CsvExport(audit).export(GUEST, REPORT)

    assert list(audit) == []


# ------------------------------------------------------------------ the runs


def test_the_stage_one_run() -> None:
    """stage one's run refuses Mert in both copies and prints Deniz's two audit lines"""
    assert by(copies.stage_one) == [
        "Stage one, Mert asks for a CSV file: Mert may not export reports",
        "Stage one, Mert asks for an HTML file: Mert may not export reports",
        "Stage one, a copy per format, audit log: [Deniz exported sales-october.csv "
        "(2 rows), Deniz exported sales-october.html (2 rows)]",
    ]


def test_the_stage_two_run() -> None:
    """stage two's run refuses Mert and prints Deniz's two audit lines"""
    assert by(switching.stage_two) == [
        "Stage two, Mert asks for a CSV file: Mert may not export reports",
        "Stage two, Mert asks for an HTML file: Mert may not export reports",
        "Stage two, one class with a switch, audit log: [Deniz exported "
        "sales-october.csv (2 rows), Deniz exported sales-october.html (2 rows)]",
    ]


def test_the_missing_audit_run() -> None:
    """the run prints the Markdown file, refuses Mert, and prints the CSV audit line only"""
    assert by(base_class.missing_audit) == [
        "Stage three, the Markdown file:",
        "| customer | amount |",
        "|---|---|",
        "| Ayse | 1200 |",
        "| Deniz | 800 |",
        "Stage three, Mert asks for a Markdown file: Mert may not export reports",
        "Stage three, a CSV and a Markdown export, audit log: [Deniz exported "
        "sales-october.csv (2 rows)]",
        "The Markdown export is missing: MarkdownExport never calls _record_audit.",
    ]
