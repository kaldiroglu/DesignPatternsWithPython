"""Stage one: the feed calls every reader itself.

When the price changes, the feed tells the chart, the ticker and the alert at once. It
works, and no change is ever missed. What it costs:

- The feed knows every reader by class. A fourth reader is an edit to the feed.
- A reader cannot stop reading while the program runs; it is a field of the feed.
- The feed cannot be reused, or tested, without all three readers.
"""

from dataclasses import dataclass, field

from dev.kaldiroglu.observer.price.common import Chart, PriceAlert, Ticker, screens


@dataclass
class DirectPriceFeed:
    """Stage one: a feed with a field for each of the three screens."""

    chart: Chart
    ticker: Ticker
    alert: PriceAlert
    _price: int = field(default=0, init=False)

    @property
    def price(self) -> int:
        return self._price

    @price.setter
    def price(self, price: int) -> None:
        """Sets the price and tells every screen."""
        self._price = price
        self.chart.add(price)
        self.ticker.show(price)
        self.alert.check(price)


def stage_one() -> None:
    """Stage one: the feed calls every screen, after each of four prices."""
    chart, ticker, alert = Chart(), Ticker(), PriceAlert(105)
    direct = DirectPriceFeed(chart, ticker, alert)
    for price in (102, 106, 100, 103):
        direct.price = price
        print(screens("Stage one, the feed calls every screen:", chart, ticker, alert))
