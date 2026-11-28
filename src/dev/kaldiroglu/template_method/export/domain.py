"""What every stage of the report export shares: the report, its users, the audit log, and the
sample data the runs export.
"""

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Sale:
    """One row of the report."""

    customer: str
    amount: Decimal


@dataclass(frozen=True)
class Report:
    """A report: a title and its rows. Iterating a report gives its sales, in order."""

    title: str
    sales: tuple[Sale, ...]

    def __iter__(self) -> Iterator[Sale]:
        return iter(self.sales)

    def __len__(self) -> int:
        return len(self.sales)


@dataclass(frozen=True)
class User:
    """Someone who asks for an export. Only some users may export reports."""

    name: str
    may_export: bool


@dataclass(frozen=True)
class Export:
    """The result of one export: a file name and its contents."""

    file_name: str
    content: str


class ExportNotAllowedError(PermissionError):
    """The user may not export reports. Nothing was made when this is raised."""

    def __init__(self, user: User) -> None:
        super().__init__(f"{user.name} may not export reports")


class AuditLog:
    """The record the auditors read. Every export must add one line here, after the file is
    made. This is the promise of the story.

    Iterating the log gives its lines, oldest first, and `len()` counts them.
    """

    def __init__(self) -> None:
        self._lines: list[str] = []

    def record(self, user: User, export: Export, rows: int) -> None:
        self._lines.append(f"{user.name} exported {export.file_name} ({rows} rows)")

    def __iter__(self) -> Iterator[str]:
        return iter(self._lines)

    def __len__(self) -> int:
        return len(self._lines)


REPORT = Report("sales-october", (Sale("Ayse", Decimal(1200)), Sale("Deniz", Decimal(800))))
"""The report that every run exports."""

DENIZ = User("Deniz", may_export=True)
"""A user who may export the report."""

MERT = User("Mert", may_export=False)
"""A user who may not export the report."""


def refusal(export: Callable[[], object]) -> str:
    """Runs an export that should be refused, and returns the reason it was refused."""
    try:
        export()
    except ExportNotAllowedError as refused:
        return str(refused)
    return "exported"


def listed(items: Iterable[object]) -> str:
    """The items in square brackets, separated by commas, each as `str` shows it."""
    return f"[{', '.join(map(str, items))}]"
