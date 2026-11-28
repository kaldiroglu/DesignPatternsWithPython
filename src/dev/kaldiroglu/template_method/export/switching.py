"""Stage two: one class, and a `match` on the format inside the steps that differ.

This is better than stage one. The algorithm is written once: the permission check comes
first and the audit line comes last, for every format.

What it costs: every format lives in this class. A new format is a new member of `Format`
and a new case in three `match` statements, and a team that owns its own format cannot add
it without editing this module.
"""

from enum import Enum, auto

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


class Format(Enum):
    """The formats stage two knows. A new format is a new member and a new case."""

    CSV = auto()
    HTML = auto()


class SwitchingExporter:
    """Stage two: one exporter for every format, with a `match` in each step that differs."""

    def __init__(self, audit: AuditLog) -> None:
        self._audit = audit

    def export(self, user: User, report: Report, file_format: Format) -> Export:
        if not user.may_export:
            raise ExportNotAllowedError(user)
        match file_format:
            case Format.CSV:
                content = "customer,amount\n"
            case Format.HTML:
                content = "<table>\n<tr><th>customer</th><th>amount</th></tr>\n"
        for sale in report:
            match file_format:
                case Format.CSV:
                    content += f"{sale.customer},{sale.amount}\n"
                case Format.HTML:
                    content += f"<tr><td>{sale.customer}</td><td>{sale.amount}</td></tr>\n"
        if file_format is Format.HTML:
            content += "</table>\n"
        match file_format:
            case Format.CSV:
                extension = ".csv"
            case Format.HTML:
                extension = ".html"
        export = Export(f"{report.title}{extension}", content)
        self._audit.record(user, export, len(report))
        return export


def stage_two() -> None:
    """Stage two: one class with a match refuses Mert twice, and audits Deniz's two exports."""
    audit = AuditLog()
    exporter = SwitchingExporter(audit)
    exporter.export(DENIZ, REPORT, Format.CSV)
    exporter.export(DENIZ, REPORT, Format.HTML)
    print("Stage two, Mert asks for a CSV file: "
          + refusal(lambda: exporter.export(MERT, REPORT, Format.CSV)))
    print("Stage two, Mert asks for an HTML file: "
          + refusal(lambda: exporter.export(MERT, REPORT, Format.HTML)))
    print(f"Stage two, one class with a switch, audit log: {listed(audit)}")
