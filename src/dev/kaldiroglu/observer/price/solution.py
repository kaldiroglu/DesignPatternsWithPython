"""The pattern: a feed that tells its listeners about every change.

`PriceFeed` is the Subject and `PriceListener` the Observer. `Chart`, `Ticker` and
`PriceAlert` are the ConcreteObservers. `PriceChange` is what the feed sends: the symbol,
the old price and the new price.

A listener is anything that can be called with a `PriceChange`: an object with a
`__call__` method, such as the three screens, or a plain function or a lambda. The feed
calls its listeners at the moment the price changes, so no change is missed, not even a
spike that is undone a moment later.
"""

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.observer.price import change_only
from dev.kaldiroglu.observer.price import common


@dataclass(frozen=True)
class PriceChange:
    """The event: what changed, from what, to what. Sent to every listener."""

    symbol: str
    old_price: int
    new_price: int


@runtime_checkable
class PriceListener(Protocol):
    """The Observer: anything that wants to hear about price changes.

    It has one member, `__call__`, so a function can be a listener too. The screens do not
    inherit from it; an object with the right `__call__` is a listener.
    """

    def __call__(self, change: PriceChange, /) -> None: ...


class PriceFeed:
    """The Subject: a feed that tells its listeners about every change.

    It knows its listeners only as `PriceListener`s, not the chart, the ticker or the
    alert. Any listener can subscribe or unsubscribe while the program runs.

    It sets the price before it tells anyone, so a listener that reads `price` sees the
    new one. It tells a copy of its list, so a listener that unsubscribes while it is told
    does not change the loop.
    """

    symbol: str
    _price: int
    _listeners: list[PriceListener]

    def __init__(self, symbol: str, price: int) -> None:
        self.symbol = symbol
        self._price = price
        self._listeners = []

    def subscribe(self, listener: PriceListener) -> None:
        self._listeners.append(listener)

    def unsubscribe(self, listener: PriceListener) -> None:
        self._listeners.remove(listener)

    @property
    def price(self) -> int:
        return self._price

    @price.setter
    def price(self, new_price: int) -> None:
        """Sets the price and tells every listener, unless the price is the same."""
        if new_price == self._price:
            return
        change = PriceChange(self.symbol, self._price, new_price)
        self._price = new_price
        for listener in list(self._listeners):
            listener(change)


class Chart:
    """A ConcreteObserver: draws every new price."""

    _points: list[int]

    def __init__(self) -> None:
        self._points = []

    def __call__(self, change: PriceChange) -> None:
        self._points.append(change.new_price)

    @property
    def points(self) -> list[int]:
        """A copy of the prices drawn, oldest first."""
        return list(self._points)


class Ticker:
    """A ConcreteObserver: shows the latest price and whether it went up or down."""

    shown: str

    def __init__(self) -> None:
        self.shown = ""

    def __call__(self, change: PriceChange) -> None:
        arrow = "up" if change.new_price > change.old_price else "down"
        self.shown = f"{change.symbol} {change.new_price} {arrow}"


class PriceAlert:
    """A ConcreteObserver: fires once when the price reaches its limit."""

    limit: int
    fired: bool

    def __init__(self, limit: int) -> None:
        self.limit = limit
        self.fired = False

    def __call__(self, change: PriceChange) -> None:
        if change.new_price >= self.limit:
            self.fired = True


def _listed(items: list[str]) -> str:
    return f"[{', '.join(items)}]"


def ten_seconds_polling() -> str:
    """Stage three's readers poll ten times a second: 100 polls in ten seconds."""
    feed = common.PriceFeed(100)
    chart, alert = common.Chart(), common.PriceAlert(105)
    readers = change_only.ChangeOnlyReaders(feed, chart, common.Ticker(), alert)
    reads_before = feed.reads
    for _ in change_only.ten_seconds(feed, readers):
        pass
    return (f"Polling:   chart {chart.points}, alert fired: {alert.fired}, "
            f"reads {feed.reads - reads_before}")


def ten_seconds_listeners() -> str:
    """The pattern: the feed tells its listeners, one of them a lambda."""
    feed = PriceFeed("ACME", 100)
    chart, ticker, alert = Chart(), Ticker(), PriceAlert(105)
    for screen in (chart, ticker, alert):
        feed.subscribe(screen)
    log: list[str] = []
    feed.subscribe(lambda change: log.append(f"{change.old_price}->{change.new_price}"))
    for price in (102, 106, 100, 103):
        feed.price = price
    return (f"Listeners: chart {chart.points}, alert fired: {alert.fired}, "
            f"ticker {ticker.shown}, lambda {_listed(log)}")


def listeners() -> None:
    """Three screens and a lambda listen: every change reaches them, and the alert fires."""
    print(ten_seconds_listeners())


def two_ways() -> None:
    """The same ten seconds of prices, read by stage three's polling and by listeners."""
    print(ten_seconds_polling())
    print(ten_seconds_listeners())
