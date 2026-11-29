"""A Bridge put in after the fact: a required form over an engine that already works.

The engine keeps its own callers, the regulation's form works over it, and a second
engine costs one class and no report.
"""

import inspect
from typing import get_protocol_members

from dev.kaldiroglu.bridge.retrofit import reports
from dev.kaldiroglu.bridge.retrofit.reports import (
    AuditedReport,
    LegacyEngine,
    PurchasedEngine,
    QuarterlyReport,
    RegulatoryReport,
    VendorClient,
)


def defined_in_reports() -> list[type]:
    return [value for value in vars(reports).values()
            if isinstance(value, type) and value.__module__ == reports.__name__]


def test_the_engine_callers_are_undisturbed() -> None:
    """the engine's own callers keep working, untouched"""
    engine = LegacyEngine()

    assert "SELECT HEADCOUNT" in engine.report_directly("select headcount")
    assert engine.open_sessions == 0, "the engine cleaned up after itself, as always"


def test_the_standard_is_satisfied() -> None:
    """the required form works over an engine it was never designed for"""
    engine = LegacyEngine()
    report = QuarterlyReport(engine)

    rows = report.submit("2026-Q1")

    assert len(rows) == 1
    assert "QUARTER 2026-Q1" in rows[0]
    assert report.engine.name == "legacy"
    assert engine.open_sessions == 0
    assert engine.statements_seen == ("select ledger for quarter 2026-Q1",)


def test_the_second_engine_changes_no_report() -> None:
    """a second engine costs one class, and no report is touched"""
    quarterly = QuarterlyReport(PurchasedEngine())
    audited = AuditedReport(PurchasedEngine())

    assert quarterly.engine.name == "purchased"
    assert "conn[ledger]" in quarterly.submit("2026-Q2")[0]
    assert audited.submit("2026-Q2")[0].endswith("[audited]")


def test_the_engine_is_an_attribute() -> None:
    """the engine can be swapped on a report that already exists"""
    report = AuditedReport(LegacyEngine())
    assert report.engine.name == "legacy"

    report.engine = PurchasedEngine()  # the same report object

    assert report.engine.name == "purchased"
    assert report.submit("2026-Q3")[0].endswith("[audited]")


def test_the_two_sides_are_different() -> None:
    """the implementor does not mirror the abstraction: no report operations on it"""
    members = sorted(get_protocol_members(VendorClient))

    assert members == ["name", "open", "pull", "release"]
    assert "submit" not in members


def test_both_sides_are_families() -> None:
    """both sides are hierarchies, which is what makes it a Bridge and not an Adapter"""
    assert inspect.isabstract(RegulatoryReport)
    assert issubclass(QuarterlyReport, RegulatoryReport)
    assert issubclass(AuditedReport, RegulatoryReport)
    assert isinstance(LegacyEngine(), VendorClient)
    assert isinstance(PurchasedEngine(), VendorClient)

    classes = defined_in_reports()
    report_kinds = [each for each in classes
                    if issubclass(each, RegulatoryReport) and each is not RegulatoryReport]
    engines = [each for each in classes if each is not VendorClient
               and not issubclass(each, RegulatoryReport) and isinstance(each(), VendorClient)]

    assert len(report_kinds) == 2, "refined abstractions"
    assert len(engines) == 2, "engines behind the standard"
    assert len(report_kinds) + len(engines) == 4, "m + n"
    assert len(report_kinds) * len(engines) == 4, "m x n: equal at two by two, and never again"
