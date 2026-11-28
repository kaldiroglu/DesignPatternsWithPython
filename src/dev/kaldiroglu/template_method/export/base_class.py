"""Stage three: a base class with the shared steps, and each format writes its own `export`.

This is the best of the three designs. No step is copied: the permission check and the
audit line are written once, in `ExportSupport`. And any team can add a format by writing
a subclass; nothing in `ExportSupport` changes.

What it does not share is the order. Each subclass writes `export` itself and decides
which helpers to call, and when. `MarkdownExport` was written later, by someone new, and it
never calls `_record_audit`. The auditors do not see its exports. The steps are shared; the
algorithm is not.
"""

from abc import ABC, abstractmethod

from dev.kaldiroglu.template_method.export.domain import (
    DENIZ,
    MERT,
    REPORT,
    AuditLog,
    Export,
    ExportNotAllowedError,
    Report,
    User,
    listed,
    refusal,
)


class ExportSupport(ABC):
    """Stage three: the shared steps. A subclass writes `export` and calls them itself."""

    def __init__(self, audit: AuditLog) -> None:
        self._audit = audit

    @abstractmethod
    def export(self, user: User, report: Report) -> Export:
        """Makes the file. Each format writes all of it, in the order it chooses."""

    def _check_permission(self, user: User) -> None:
        if not user.may_export:
            raise ExportNotAllowedError(user)

    def _record_audit(self, user: User, export: Export, report: Report) -> None:
        self._audit.record(user, export, len(report))


class CsvExport(ExportSupport):
    """Stage three: CSV, with the steps called in the right order."""

    def export(self, user: User, report: Report) -> Export:
        self._check_permission(user)
        content = "customer,amount\n"
        for sale in report:
            content += f"{sale.customer},{sale.amount}\n"
        export = Export(f"{report.title}.csv", content)
        self._record_audit(user, export, report)
        return export


class MarkdownExport(ExportSupport):
    """Stage three: Markdown, added later by a new team member.

    It runs, it makes a correct file, and it checks the permission. It never calls
    `_record_audit`, so its exports are missing from the audit log. Nothing in the design
    could stop this: `export` is the subclass's method to write.
    """

    def export(self, user: User, report: Report) -> Export:
        self._check_permission(user)
        content = "| customer | amount |\n|---|---|\n"
        for sale in report:
            content += f"| {sale.customer} | {sale.amount} |\n"
        return Export(f"{report.title}.md", content)


def missing_audit() -> None:
    """Stage three: the Markdown file is correct, and the audit log has only the CSV export."""
    audit = AuditLog()
    CsvExport(audit).export(DENIZ, REPORT)
    print("Stage three, the Markdown file:\n"
          + MarkdownExport(audit).export(DENIZ, REPORT).content, end="")
    print("Stage three, Mert asks for a Markdown file: "
          + refusal(lambda: MarkdownExport(audit).export(MERT, REPORT)))
    print(f"Stage three, a CSV and a Markdown export, audit log: {listed(audit)}")
    print("The Markdown export is missing: MarkdownExport never calls _record_audit.")
