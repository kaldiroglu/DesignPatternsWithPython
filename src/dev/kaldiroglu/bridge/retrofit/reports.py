"""A regulation arrives over a system that already works, and nothing is rewritten.

The system works and its callers work, and a regulator now requires reports through the
regulator's own form. Rewriting is not an option, and changing the engine's operations
would break every caller in the company. So the required form becomes the
Abstraction, and the engine we already have becomes an Implementor.

`submit` is the operation the regulation names. The engine has nothing called that:
`submit` is built from three of the engine's primitive operations, `open`, `pull` and
`release`. `LegacyEngine.report_directly` is a caller from ten years ago, and it still
works without a change.

One existing class fitted to one required form, after both were written, is an
Adapter. It is a Bridge when both sides are families: the required form has
subtypes, and a second engine arrives behind it.
"""

from abc import ABC, abstractmethod
from typing import Protocol, final, runtime_checkable


@runtime_checkable
class VendorClient(Protocol):
    """The Implementor: a vendor's own client library, in the vendor's own words.

    These are the calls the engine had before the regulation: open a session, pull rows,
    give the session back. Nothing here is shaped like the required form: no `query`,
    no `report`, no `submit`. If it were, there would be two names for one thing and no
    bridge.
    """

    @property
    def name(self) -> str:
        """What this engine calls itself in a log line."""
        ...

    def open(self, database: str) -> str:
        """Opens a session and returns this vendor's handle for it."""
        ...

    def pull(self, handle: str, statement: str) -> list[str]:
        """Pulls rows for a statement in this vendor's own dialect."""
        ...

    def release(self, handle: str) -> None:
        """Gives the session back."""
        ...


class LegacyEngine:
    """A ConcreteImplementor: the system from the last decade, and the reason none of this
    can be rewritten. It has callers all over the company that use it directly."""

    name = "legacy"

    def __init__(self) -> None:
        self._statements: list[str] = []
        self.open_sessions = 0

    def open(self, database: str) -> str:
        self.open_sessions += 1
        return f"legacy-session-{self.open_sessions}:{database}"

    def pull(self, handle: str, statement: str) -> list[str]:
        self._statements.append(statement)
        return [f"{handle} | {statement.upper()}"]

    def release(self, handle: str) -> None:
        self.open_sessions -= 1

    def report_directly(self, statement: str) -> str:
        """A caller that has existed for ten years and knows nothing about the
        regulation."""
        handle = self.open("payroll")
        row = self.pull(handle, statement)[0]
        self.release(handle)
        return row

    @property
    def statements_seen(self) -> tuple[str, ...]:
        """The statements that reached the engine, so a test can see them."""
        return tuple(self._statements)


class PurchasedEngine:
    """A ConcreteImplementor: the engine bought next year, which is why this is a Bridge
    and not an Adapter. It names sessions and returns rows in its own way, and no report
    class knows it exists."""

    name = "purchased"

    def open(self, database: str) -> str:
        return f"conn[{database}]"

    def pull(self, handle: str, statement: str) -> list[str]:
        return [f"{handle} >> {statement.lower()}"]

    def release(self, handle: str) -> None:
        """This vendor keeps its sessions in a pool, so there is nothing to give back."""


class RegulatoryReport(ABC):
    """The Abstraction: the form the regulation requires, which we do not get to
    design.

    It holds the engine in a public attribute, and the engine can change on a report that
    already exists: `report.engine = PurchasedEngine()`. The engine itself is not
    rewritten: none of its methods change.
    """

    def __init__(self, engine: VendorClient) -> None:
        self.engine = engine

    @final
    def submit(self, period: str) -> list[str]:
        """The one operation the regulation names, built from the engine's primitive
        operations."""
        handle = self.engine.open("ledger")
        try:
            return self._decorate_rows(self.engine.pull(handle, self._statement_for(period)))
        finally:
            self.engine.release(handle)

    @abstractmethod
    def _statement_for(self, period: str) -> str: ...

    def _decorate_rows(self, rows: list[str]) -> list[str]:
        return rows


class QuarterlyReport(RegulatoryReport):
    """A RefinedAbstraction. The required form has subtypes of its own, which is the
    half of the argument an Adapter never has."""

    def _statement_for(self, period: str) -> str:
        return f"select ledger for quarter {period}"


class AuditedReport(RegulatoryReport):
    """A second RefinedAbstraction, added when the regulation changed. It marks every row,
    and it names no engine."""

    def _statement_for(self, period: str) -> str:
        return f"select ledger for quarter {period} with lineage"

    def _decorate_rows(self, rows: list[str]) -> list[str]:
        return [f"{row}  [audited]" for row in rows]
