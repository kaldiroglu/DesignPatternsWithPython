"""The market data feed without the pattern: every quote carries a full copy of its
instrument's description.

The description of AAPL is the same on every AAPL tick. Here each tick decodes it again and
keeps it, so a hundred thousand ticks for four instruments hold a hundred thousand symbol
strings.
"""

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

TICKS_PER_INSTRUMENT = 25_000


class Wire:
    """Decodes a field out of a network buffer, as a real feed handler does, and counts the
    fields it decodes.

    This class keeps the example true. Written with string literals, the problem seems to
    cost nothing: a literal is one constant of the code that holds it, so a loop that
    passes `"AAPL"` passes the same object every time, and the memory the solution should
    save is already saved by accident. A real handler receives bytes, and decoding bytes
    makes a new string every time. That is why the problem is real on a trading floor and
    cannot be seen in a toy.
    """

    def __init__(self) -> None:
        self.decoded = 0

    def decode(self, field: str) -> str:
        """Decodes one field: a new string object for every call, as on a real feed."""
        self.decoded += 1
        return field.encode("utf-8").decode("utf-8")

    def reset(self) -> None:
        self.decoded = 0


wire = Wire()
"""The one wire every tick of this stage is decoded from."""


@dataclass(frozen=True, slots=True)
class Quote:
    """A tick that carries a full copy of its instrument: thirteen attributes, eight of
    them about the instrument and not about the tick."""

    symbol: str
    exchange: str
    currency: str
    isin: str
    sector: str
    company_name: str
    tick_size: Decimal
    lot_size: int

    bid: Decimal
    ask: Decimal
    last: Decimal
    volume: int
    timestamp: datetime


class FeedHandler:
    """Takes in ticks and keeps them. Each description arrives with every tick, and stays
    for as long as the tick is kept."""

    def __init__(self) -> None:
        self._quotes: list[Quote] = []

    def on_tick(self, symbol: str, exchange: str, currency: str, isin: str, sector: str,
                company_name: str, tick_size: Decimal, lot_size: int,
                bid: Decimal, ask: Decimal, last: Decimal, volume: int) -> None:
        self._quotes.append(Quote(symbol, exchange, currency, isin, sector, company_name,
                                  tick_size, lot_size, bid, ask, last, volume,
                                  datetime.now(UTC)))

    def __len__(self) -> int:
        return len(self._quotes)

    @property
    def quotes(self) -> tuple[Quote, ...]:
        return tuple(self._quotes)


def _tick(feed: FeedHandler, symbol: str, exchange: str, currency: str, isin: str,
          sector: str, company_name: str, tick_size: str, lot_size: int,
          bid: str, ask: str, last: str, volume: int) -> None:
    """One tick, with every field arriving off the wire as a new object."""
    feed.on_tick(wire.decode(symbol), wire.decode(exchange), wire.decode(currency),
                 wire.decode(isin), wire.decode(sector), wire.decode(company_name),
                 Decimal(tick_size), lot_size,
                 Decimal(bid), Decimal(ask), Decimal(last), volume)


def a_morning_of_ticks() -> None:
    """Without the pattern: four instruments, and one symbol object for every tick."""
    wire.reset()
    feed = FeedHandler()

    for _ in range(TICKS_PER_INSTRUMENT):
        _tick(feed, "AAPL", "NASDAQ", "USD", "US0378331005", "Technology", "Apple Inc.",
              "0.01", 100, "190.00", "190.05", "190.02", 100)
        _tick(feed, "MSFT", "NASDAQ", "USD", "US5949181045", "Technology",
              "Microsoft Corporation", "0.01", 100, "420.10", "420.15", "420.12", 50)
        _tick(feed, "BMW.DE", "XETRA", "EUR", "DE0005190003", "Automotive",
              "Bayerische Motoren Werke AG", "0.01", 1, "90.50", "90.55", "90.52", 200)
        _tick(feed, "7203.T", "TSE", "JPY", "JP3633400001", "Automotive",
              "Toyota Motor Corporation", "0.5", 100, "3000", "3001", "3000", 1000)

    quotes = feed.quotes
    instruments = {(quote.symbol, quote.exchange) for quote in quotes}
    symbol_objects = {id(quote.symbol) for quote in quotes}

    print(f"Quotes ingested                     : {len(feed):,}")
    print(f"Instruments in the universe         : {len(instruments)}")
    print(f"Distinct symbol objects retained    : {len(symbol_objects):,}")
    print(f"Strings decoded off the wire        : {wire.decoded:,}")
    print()
    print("Four instruments. One symbol object per tick, held forever.")
