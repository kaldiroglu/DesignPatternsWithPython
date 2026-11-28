"""The pattern: the export algorithm, written once, in `ReportExporter.export`.

`ReportExporter` is the AbstractClass, and its `export` is the template method. It checks
the permission first and writes the audit line last, for every format. The steps that differ
by format are the primitive operations `_header`, `_row` and `_extension`, which each
format must write. `_footer` is a hook: it returns an empty string here, and a format may
override it.

`CsvExporter`, `HtmlExporter` and `MarkdownExporter` are the ConcreteClasses. They write
only the text of their format, and none of them has an `export` of its own.
"""

from abc import ABC, abstractmethod
from typing import final

from dev.kaldiroglu.template_method.export.base_class import CsvExport, MarkdownExport
from dev.kaldiroglu.template_method.export.domain import (
    DENIZ,
    REPORT,
    AuditLog,
    Export,
    ExportNotAllowedError,
    Report,
    Sale,
    User,
    listed,
)


class ReportExporter(ABC):
    """The AbstractClass: the export algorithm, written once.

    `export` is the template method. It fixes the order of the steps: the permission check
    is always first and the audit line is always last. Compare `base_class.ExportSupport`,
    where each subclass wrote `export` itself.

    `export` is marked `@final`. A type checker reports a subclass that overrides it. Python
    itself does not check this when the program runs: the marker tells readers and tools
    that the order of the steps belongs to this class.

    The primitive operations `_header`, `_row` and `_extension` are abstract, so a subclass
    must write them, and a subclass that leaves one out cannot be created. `_footer` is a
    hook: it adds nothing here, and a subclass may override it. The leading underscore says
    that these methods are for subclasses to write and for `export` to call, not for
    clients.

    The subclass never calls the steps; the template method calls them. GoF call this "the
    Hollywood principle," that is, "Don't call us, we'll call you" (Design Patterns, p. 327).
    """

    def __init__(self, audit: AuditLog) -> None:
        self._audit = audit

    @final
    def export(self, user: User, report: Report) -> Export:
        """The template method."""
        if not user.may_export:
            raise ExportNotAllowedError(user)
        content = self._header() + "".join(map(self._row, report)) + self._footer()
        export = Export(f"{report.title}{self._extension()}", content)
        self._audit.record(user, export, len(report))
        return export

    @abstractmethod
    def _header(self) -> str:
        """A primitive operation: every format must write its header."""

    @abstractmethod
    def _row(self, sale: Sale) -> str:
        """A primitive operation: one line of the file for one sale."""

    @abstractmethod
    def _extension(self) -> str:
        """A primitive operation: ".csv", ".html", and so on."""

    def _footer(self) -> str:
        """A hook: most formats need nothing after the rows."""
        return ""


class CsvExporter(ReportExporter):
    """A ConcreteClass: only the text of a CSV file. It has no `export` of its own."""

    def _header(self) -> str:
        return "customer,amount\n"

    def _row(self, sale: Sale) -> str:
        return f"{sale.customer},{sale.amount}\n"

    def _extension(self) -> str:
        return ".csv"


class HtmlExporter(ReportExporter):
    """A ConcreteClass that also uses the hook: an HTML table must be closed."""

    def _header(self) -> str:
        return "<table>\n<tr><th>customer</th><th>amount</th></tr>\n"

    def _row(self, sale: Sale) -> str:
        return f"<tr><td>{sale.customer}</td><td>{sale.amount}</td></tr>\n"

    def _extension(self) -> str:
        return ".html"

    def _footer(self) -> str:
        return "</table>\n"


class MarkdownExporter(ReportExporter):
    """A ConcreteClass added later, by the same new team member as in stage three.

    This time there is nothing to forget. The template method writes the audit line, and
    this class only gives the text of a Markdown table.
    """

    def _header(self) -> str:
        return "| customer | amount |\n|---|---|\n"

    def _row(self, sale: Sale) -> str:
        return f"| {sale.customer} | {sale.amount} |\n"

    def _extension(self) -> str:
        return ".md"


def three_exports() -> None:
    """Exports the report in the three formats and prints each file."""
    audit = AuditLog()
    for exporter in (CsvExporter(audit), HtmlExporter(audit), MarkdownExporter(audit)):
        export = exporter.export(DENIZ, REPORT)
        print(f"--- {export.file_name}")
        print(export.content, end="")


def audit_logs() -> None:
    """Runs stage three and the template method on the same report, and prints both audit logs."""
    before = AuditLog()
    CsvExport(before).export(DENIZ, REPORT)
    MarkdownExport(before).export(DENIZ, REPORT)
    print(f"Stage three, two exports, audit log: {listed(before)}")

    after = AuditLog()
    CsvExporter(after).export(DENIZ, REPORT)
    HtmlExporter(after).export(DENIZ, REPORT)
    MarkdownExporter(after).export(DENIZ, REPORT)
    print(f"Template method, three exports, audit log: {listed(after)}")
