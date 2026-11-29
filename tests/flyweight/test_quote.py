"""The market data feed: a toy with literals shows no problem, a feed that decodes bytes
does, and the registry keeps one instrument for each symbol.
"""

import dataclasses
import threading
from datetime import time
from decimal import Decimal

import pytest
from printed import by

from dev.kaldiroglu.flyweight.quote import problem, solution
from dev.kaldiroglu.flyweight.quote.solution import FeedHandler, Instrument, InstrumentRegistry

TICKS = 10_000


def define_apple(registry: InstrumentRegistry, sector: str = "Technology") -> Instrument:
    return registry.define("AAPL", "NASDAQ", "USD", "US0378331005", sector, "Apple Inc.",
                           Decimal("0.01"), 100, time(9, 30), time(16, 0))


def registry_with_apple() -> InstrumentRegistry:
    registry = InstrumentRegistry()
    define_apple(registry)
    return registry


# ------------------------------------------------------------------ the problem


def test_literals_hide_the_problem() -> None:
    """a string literal is one constant of the code that holds it, so a loop that uses it
    passes the same object every time: which is why a toy shows no saving to make"""
    def symbol() -> str:
        return "AAPL"

    assert symbol() is symbol()
    assert len({id(symbol()) for _ in range(1_000)}) == 1


def test_decoded_fields_are_new_objects() -> None:
    """decoded off the wire, the same symbol is equal and is not the same object"""
    wire = problem.Wire()

    first = wire.decode("AAPL")
    second = wire.decode("AAPL")

    assert first == second
    assert first is not second
    assert wire.decoded == 2


def test_the_problem_keeps_a_symbol_object_for_every_tick() -> None:
    """the problem keeps one symbol object for each tick: one instrument, ten thousand
    symbols"""
    wire = problem.Wire()
    feed = problem.FeedHandler()
    for _ in range(TICKS):
        feed.on_tick(wire.decode("AAPL"), wire.decode("NASDAQ"), wire.decode("USD"),
                     wire.decode("US0378331005"), wire.decode("Technology"),
                     wire.decode("Apple Inc."), Decimal("0.01"), 100,
                     Decimal("190.00"), Decimal("190.05"), Decimal("190.02"), 1)

    quotes = feed.quotes

    assert len(feed) == TICKS
    assert len({(quote.symbol, quote.exchange) for quote in quotes}) == 1
    assert len({id(quote.symbol) for quote in quotes}) == TICKS


# ------------------------------------------------------------------ the solution


def test_the_solution_keeps_one_instrument() -> None:
    """the solution keeps one symbol object, however many ticks arrive"""
    registry = registry_with_apple()
    feed = FeedHandler(registry)
    aapl = registry.get("AAPL", "NASDAQ")
    assert aapl is not None
    for _ in range(TICKS):
        feed.on_tick(aapl, Decimal("190.00"), Decimal("190.05"), Decimal("190.02"), 1)

    quotes = feed.quotes

    assert len(feed) == TICKS
    assert len({id(quote.instrument.symbol) for quote in quotes}) == 1
    assert all(quote.instrument is aapl for quote in quotes)
    assert feed.distinct_instruments == 1


def test_the_tick_has_six_attributes_instead_of_thirteen() -> None:
    """the quote of the problem has thirteen attributes, and the solution's has six"""
    assert len(dataclasses.fields(problem.Quote)) == 13
    assert [field.name for field in dataclasses.fields(solution.Quote)] == [
        "instrument", "bid", "ask", "last", "volume", "timestamp"]


def test_defining_twice_returns_the_same_object() -> None:
    """defining the same instrument twice returns the same object"""
    registry = registry_with_apple()

    again = define_apple(registry)

    assert registry.get("AAPL", "NASDAQ") is again
    assert len(registry) == 1


def test_a_different_second_definition_is_refused() -> None:
    """a second definition that differs is refused, and the holders' instrument does not
    change under them"""
    registry = registry_with_apple()

    with pytest.raises(ValueError, match="AAPL@NASDAQ"):
        define_apple(registry, sector="Consumer Electronics")

    aapl = registry.get("AAPL", "NASDAQ")
    assert aapl is not None
    assert aapl.sector == "Technology"
    assert len(registry) == 1


def test_eight_threads_on_the_first_tick_get_one_instrument() -> None:
    """eight threads that define AAPL at the same moment get one instrument, and none of
    them sees a conflict"""
    registry = InstrumentRegistry()
    start = threading.Barrier(8)
    results: list[Instrument] = []
    failures: list[BaseException] = []

    def define() -> None:
        start.wait()
        try:
            results.append(define_apple(registry))
        except BaseException as failure:
            failures.append(failure)

    threads = [threading.Thread(target=define) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert failures == []
    assert len(registry) == 1
    assert len({id(instrument) for instrument in results}) == 1


def test_an_instrument_cannot_change() -> None:
    """an instrument is frozen, and two equal descriptions are two objects that are not
    equal: instruments are compared by identity"""
    aapl = define_apple(InstrumentRegistry())
    other = define_apple(InstrumentRegistry())

    with pytest.raises(dataclasses.FrozenInstanceError):
        aapl.sector = "Retail"  # type: ignore[misc]
    assert aapl != other


# ------------------------------------------------------------------ the runs


def test_the_problem_run() -> None:
    """the quote-problem run prints 100,000 quotes, 4 instruments, 100,000 symbol objects
    and 600,000 decoded strings"""
    assert by(problem.a_morning_of_ticks) == [
        "Quotes ingested                     : 100,000",
        "Instruments in the universe         : 4",
        "Distinct symbol objects retained    : 100,000",
        "Strings decoded off the wire        : 600,000",
        "",
        "Four instruments. One symbol object per tick, held forever.",
    ]


def test_the_solution_run() -> None:
    """the quote run prints the same 100,000 quotes, 4 instruments and 4 symbol objects"""
    assert by(solution.a_morning_of_ticks) == [
        "Quotes ingested                     : 100,000",
        "Instruments in the universe         : 4",
        "Distinct symbol objects retained    : 4",
        "",
        "Identity reuse: the feed's AAPL is the registry's AAPL : True",
    ]
