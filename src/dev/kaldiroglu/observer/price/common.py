"""What the three designs without the pattern share: the three screens, the feed of stages
two and three, and how a run prints the screens.

The promise of the story: an alert at 105 fires whenever the price reaches 105.
"""


class Chart:
    """A reader of the price: draws every price it is given."""

    def __init__(self) -> None:
        self._points: list[int] = []

    def add(self, price: int) -> None:
        self._points.append(price)

    @property
    def points(self) -> list[int]:
        """A copy of the prices drawn, oldest first."""
        return list(self._points)


class Ticker:
    """A reader of the price: shows only the latest one."""

    def __init__(self) -> None:
        self.shown = 0

    def show(self, price: int) -> None:
        self.shown = price


class PriceAlert:
    """A reader of the price: fires once when the price reaches its limit."""

    def __init__(self, limit: int) -> None:
        self.limit = limit
        self.fired = False

    def check(self, price: int) -> None:
        if price >= self.limit:
            self.fired = True


class PriceFeed:
    """Stages two and three: a feed that knows nobody.

    It only holds the price. Readers ask for it when they want it: they poll. Every read of
    `price` is counted in `reads`, to show how much of the polling finds nothing new.
    """

    def __init__(self, price: int) -> None:
        self._price = price
        self._reads = 0

    @property
    def price(self) -> int:
        """The price now. Each read adds one to `reads`."""
        self._reads += 1
        return self._price

    @price.setter
    def price(self, price: int) -> None:
        self._price = price

    @property
    def reads(self) -> int:
        """How many times the price has been read."""
        return self._reads


def screens(header: str, chart: Chart, ticker: Ticker, alert: PriceAlert) -> str:
    """What every screen shows, under a header, and a blank line after it."""
    return (f"{header}\nchart {chart.points}\nticker shows {ticker.shown}\n"
            f"alert fired: {alert.fired}\n")
