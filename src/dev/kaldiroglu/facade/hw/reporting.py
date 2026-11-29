"""Homework 2: two facades over one reporting subsystem, and only one of them helps.

| GoF role          | Class                                                 |
|-------------------|-------------------------------------------------------|
| Facade            | `ReportFacade`                                        |
| subsystem classes | `QueryEngine`, `QueryPlan`, `ResultSetCursor`, `PdfRenderer` |

`LeakyReportFacade` wraps every subsystem call, which looks like progress. Its signatures
tell the truth: a caller still builds a `QueryPlan`, still holds a `ResultSetCursor`, and
still has to know that `advance()` comes before `current()`. It adds a layer and removes
no dependency.

`ReportFacade` takes strings and returns bytes. It builds its own engine and renderer
unless it is given others, so its caller names nothing from the subsystem. A facade is
judged by what its clients have to name, not by how many classes it wraps.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class QueryPlan:
    """Subsystem class: what to read. No code outside the subsystem should need it."""

    table: str
    where: str
    limit: int


class ResultSetCursor:
    """Subsystem class: the rows of a query, read with a protocol of its own. `advance`
    moves to the next row and says whether there is one; only then may `current` be
    called."""

    def __init__(self, rows: list[str]) -> None:
        self._rows = tuple(rows)
        self._position = 0

    def advance(self) -> bool:
        self._position += 1
        return self._position <= len(self._rows)

    def current(self) -> str:
        return self._rows[self._position - 1]

    @property
    def row_count(self) -> int:
        return len(self._rows)


class QueryEngine:
    """Subsystem class: plans a query, and runs a plan."""

    def plan(self, table: str, where: str, limit: int) -> QueryPlan:
        return QueryPlan(table, where, limit)

    def execute(self, plan: QueryPlan) -> ResultSetCursor:
        return ResultSetCursor([f"{plan.table} row {number}" for number in range(1, 4)])


class PdfRenderer:
    """Subsystem class: turns a title and rows into the bytes of a document."""

    def render(self, title: str, rows: list[str]) -> bytes:
        return "\n".join([title, *rows]).encode()


class LeakyReportFacade:
    """A facade that makes nothing simpler. Every method wraps one subsystem call, and every
    signature names a subsystem class."""

    def __init__(self) -> None:
        self._engine = QueryEngine()
        self._renderer = PdfRenderer()

    def plan_for(self, table: str, where: str, limit: int) -> QueryPlan:
        return self._engine.plan(table, where, limit)

    def run(self, plan: QueryPlan) -> ResultSetCursor:
        return self._engine.execute(plan)

    def to_pdf(self, title: str, rows: list[str]) -> bytes:
        return self._renderer.render(title, rows)


@dataclass(frozen=True)
class ReportFacade:
    """The Facade: strings in, bytes out. The cursor protocol, `advance` before `current`,
    used to be in every caller; now it is here, once."""

    engine: QueryEngine = field(default_factory=QueryEngine)
    renderer: PdfRenderer = field(default_factory=PdfRenderer)

    def monthly_report(self, table: str, where: str, limit: int) -> bytes:
        cursor = self.engine.execute(self.engine.plan(table, where, limit))
        rows = []
        while cursor.advance():
            rows.append(cursor.current())
        return self.renderer.render(f"{table} — monthly", rows)


def two_facades() -> None:
    """The same report through both facades, and what each caller had to name."""
    # The leaky one. Count the subsystem types the caller had to name.
    leaky = LeakyReportFacade()
    plan = leaky.plan_for("orders", "month = 7", 100)  # a subsystem type
    cursor = leaky.run(plan)  # a subsystem type
    rows = []
    while cursor.advance():  # the subsystem's protocol
        rows.append(cursor.current())
    via_leaky = leaky.to_pdf("orders — monthly", rows)

    # The real one.
    via_facade = ReportFacade().monthly_report("orders", "month = 7", 100)

    print(f"same bytes: {via_leaky == via_facade}")
    print("""
Both produce the same report. Only one of them let the caller be
written without importing QueryPlan, ResultSetCursor, or the rule
that advance() comes before current().

A facade is judged by what its clients have to name.""")
