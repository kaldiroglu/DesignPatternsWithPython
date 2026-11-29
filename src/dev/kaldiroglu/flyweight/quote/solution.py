"""The market data feed with the Flyweight: a quote holds its prices and a shared
instrument.

| GoF role          | Class                  |
|-------------------|------------------------|
| ConcreteFlyweight | `Instrument`           |
| FlyweightFactory  | `InstrumentRegistry`   |
| Client            | `FeedHandler`, and the `Quote`s it keeps |

The same four instruments and the same hundred thousand ticks. The count that changes is
the one the problem could not keep down: the symbol objects held.

Three things to keep in mind with this design:

- The intrinsic state must not change. A changing attribute of an `Instrument` would be
  seen by every quote that holds it. So `Instrument` is frozen, and a second definition
  that differs is refused.
- `is` compares instruments. That is fast, and it is right only while every instrument
  comes from the registry.
- The registry must not grow for ever. If instruments are listed and removed all day, it
  needs a way to drop the old ones.
"""

import threading
from dataclasses import astuple, dataclass
from datetime import UTC, datetime, time
from decimal import Decimal

TICKS_PER_INSTRUMENT = 25_000


@dataclass(frozen=True, slots=True, eq=False)
class Instrument:
    """The intrinsic state, shared by every quote of this instrument. It is frozen, and
    only `InstrumentRegistry` creates one, so `is` tells two instruments apart.

    It has no `==` by value on purpose. Instruments are compared by identity everywhere,
    which is the reason to keep one of each; a value `==` would let a caller stop caring
    whether the sharing happened. `_has_same_definition_as` exists for one caller, the
    registry's check that a second definition changes nothing.
    """

    symbol: str
    exchange: str
    currency: str
    isin: str
    sector: str
    company_name: str
    tick_size: Decimal
    lot_size: int
    session_open: time
    session_close: time

    def _has_same_definition_as(self, other: "Instrument") -> bool:
        """Whether two definitions of the same symbol agree on every attribute."""
        return astuple(self) == astuple(other)


class InstrumentRegistry:
    """The FlyweightFactory: one `Instrument` for each traded symbol, however many ticks
    arrive.

    It is safe to call from several threads. A feed handler usually runs several, and two
    of them decoding the first AAPL tick at the same moment must still get one instrument.
    The look-up and the insert happen under one lock; a look-up, then an insert without
    it, would not give that.

    The key is the symbol and the exchange, and `define` takes the whole description. So a
    second call with a corrected sector, or a changed tick size, must not quietly return
    the first instrument and drop the new values. Reference data is corrected during a
    session, and losing a correction without a word is worse than taking it or refusing
    it. `define` refuses it: a description is defined once, and a different second
    description raises `ValueError`. `get` is the fast path and takes only the key.
    """

    def __init__(self) -> None:
        self._instruments: dict[tuple[str, str], Instrument] = {}
        self._lock = threading.Lock()

    def define(self, symbol: str, exchange: str, currency: str, isin: str, sector: str,
               company_name: str, tick_size: Decimal, lot_size: int,
               session_open: time, session_close: time) -> Instrument:
        """Defines an instrument, or returns the same one if it is already defined."""
        candidate = Instrument(symbol, exchange, currency, isin, sector, company_name,
                               tick_size, lot_size, session_open, session_close)
        with self._lock:
            existing = self._instruments.setdefault((symbol, exchange), candidate)
        if existing is candidate:
            return candidate
        if not existing._has_same_definition_as(candidate):
            raise ValueError(f"instrument {symbol}@{exchange} is already defined "
                             "differently; a flyweight's intrinsic state cannot change "
                             "under its holders")
        return existing

    def get(self, symbol: str, exchange: str) -> Instrument | None:
        """The shared instrument for a symbol, or `None` if the feed sent one nobody
        defined."""
        return self._instruments.get((symbol, exchange))

    def __len__(self) -> int:
        return len(self._instruments)


@dataclass(frozen=True, slots=True)
class Quote:
    """The extrinsic state of one tick, and the shared instrument. No copy of the symbol,
    the exchange or any other part of the description is kept on the tick."""

    instrument: Instrument
    bid: Decimal
    ask: Decimal
    last: Decimal
    volume: int
    timestamp: datetime


class FeedHandler:
    """Takes in ticks for instruments that the registry already holds."""

    def __init__(self, registry: InstrumentRegistry) -> None:
        self._registry = registry
        self._quotes: list[Quote] = []

    def on_tick(self, instrument: Instrument, bid: Decimal, ask: Decimal, last: Decimal,
                volume: int) -> None:
        self._quotes.append(Quote(instrument, bid, ask, last, volume, datetime.now(UTC)))

    def __len__(self) -> int:
        return len(self._quotes)

    @property
    def distinct_instruments(self) -> int:
        return len(self._registry)

    @property
    def quotes(self) -> tuple[Quote, ...]:
        return tuple(self._quotes)


def a_morning_of_ticks() -> None:
    """With the Flyweight: the same ticks, and one symbol object for each instrument."""
    registry = InstrumentRegistry()
    feed = FeedHandler(registry)

    # Reference data is defined once, before the session opens.
    aapl = registry.define("AAPL", "NASDAQ", "USD", "US0378331005", "Technology",
                           "Apple Inc.", Decimal("0.01"), 100, time(9, 30), time(16, 0))
    msft = registry.define("MSFT", "NASDAQ", "USD", "US5949181045", "Technology",
                           "Microsoft Corporation", Decimal("0.01"), 100,
                           time(9, 30), time(16, 0))
    bmw = registry.define("BMW.DE", "XETRA", "EUR", "DE0005190003", "Automotive",
                          "Bayerische Motoren Werke AG", Decimal("0.01"), 1,
                          time(9, 0), time(17, 30))
    toyota = registry.define("7203.T", "TSE", "JPY", "JP3633400001", "Automotive",
                             "Toyota Motor Corporation", Decimal("0.5"), 100,
                             time(9, 0), time(15, 0))

    for _ in range(TICKS_PER_INSTRUMENT):
        feed.on_tick(aapl, Decimal("190.00"), Decimal("190.05"), Decimal("190.02"), 100)
        feed.on_tick(msft, Decimal("420.10"), Decimal("420.15"), Decimal("420.12"), 50)
        feed.on_tick(bmw, Decimal("90.50"), Decimal("90.55"), Decimal("90.52"), 200)
        feed.on_tick(toyota, Decimal("3000"), Decimal("3001"), Decimal("3000"), 1000)

    symbol_objects = {id(quote.instrument.symbol) for quote in feed.quotes}

    print(f"Quotes ingested                     : {len(feed):,}")
    print(f"Instruments in the universe         : {feed.distinct_instruments}")
    print(f"Distinct symbol objects retained    : {len(symbol_objects):,}")
    print()
    print("Identity reuse: the feed's AAPL is the registry's AAPL : "
          f"{registry.get('AAPL', 'NASDAQ') is aapl}")
