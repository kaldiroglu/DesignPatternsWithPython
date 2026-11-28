"""Stage one: each format has its own copy of the whole algorithm.

Check the user, build the header, build a line per sale, name the file, write the audit
record. `StandaloneCsvExport` and `StandaloneHtmlExport` do the same five things in the
same order. Three of them differ: the header, the lines and the file extension.

It works. What it costs: the other two steps, the permission check and the audit line, are
the same in every copy. A fix to either must be made in every class, and a copy that is
missed is a difference that nobody sees.
"""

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


class StandaloneCsvExport:
    """Stage one, the CSV copy of the algorithm."""

    def __init__(self, audit: AuditLog) -> None:
        self._audit = audit

    def export(self, user: User, report: Report) -> Export:
        if not user.may_export:
            raise ExportNotAllowedError(user)
        content = "customer,amount\n"
        for sale in report:
            content += f"{sale.customer},{sale.amount}\n"
        export = Export(f"{report.title}.csv", content)
        self._audit.record(user, export, len(report))
        return export


class StandaloneHtmlExport:
    """Stage one, the HTML copy. Compare it with `StandaloneCsvExport`: only the text is
    different.
    """

    def __init__(self, audit: AuditLog) -> None:
        self._audit = audit

    def export(self, user: User, report: Report) -> Export:
        if not user.may_export:
            raise ExportNotAllowedError(user)
        content = "<table>\n<tr><th>customer</th><th>amount</th></tr>\n"
        for sale in report:
            content += f"<tr><td>{sale.customer}</td><td>{sale.amount}</td></tr>\n"
        content += "</table>\n"
        export = Export(f"{report.title}.html", content)
        self._audit.record(user, export, len(report))
        return export


def stage_one() -> None:
    """Stage one: a copy per format refuses Mert twice, and audits Deniz's two exports."""
    audit = AuditLog()
    StandaloneCsvExport(audit).export(DENIZ, REPORT)
    StandaloneHtmlExport(audit).export(DENIZ, REPORT)
    print("Stage one, Mert asks for a CSV file: "
          + refusal(lambda: StandaloneCsvExport(audit).export(MERT, REPORT)))
    print("Stage one, Mert asks for an HTML file: "
          + refusal(lambda: StandaloneHtmlExport(audit).export(MERT, REPORT)))
    print(f"Stage one, a copy per format, audit log: {listed(audit)}")
