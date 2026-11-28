"""Stage three: the readers poll more often, and act only when the price changed.

The best of the three. The feed still knows nobody. `ChangeOnlyReaders` is a thread that
wakes up ten times a second. The readers poll more often, so they are less late, and they
remember the last price, so an unchanged price costs one read and no work: the chart no
longer draws the same point again and again.

What it cannot fix: a reader sees the price only at the moment it asks. If the price goes
from 100 to 106 and back to 100 between two polls, no reader ever sees 106, and the alert at
105 never fires. Polling more often makes this rarer and wastes more reads; it never makes
it impossible.
"""

import time
from collections.abc import Iterator

from dev.kaldiroglu.observer.price.common import Chart, PriceAlert, PriceFeed, Ticker, screens
from dev.kaldiroglu.observer.price.polling import PollingReaders

PRICE_CHANGES: dict[int, tuple[int, ...]] = {20: (102,), 55: (106, 100), 80: (103,)}
"""Ten seconds of prices: at which tenth of a second the price changes, and to what.

At the 55th tenth the price goes to 106 and back to 100, before that tenth's poll.
"""


class ChangeOnlyReaders(PollingReaders):
    """Stage three: a thread that polls ten times a second, and tells the screens only about
    a price that is not the last one it saw.
    """

    def __init__(self, feed: PriceFeed, chart: Chart, ticker: Ticker, alert: PriceAlert,
                 interval: float = 0.1) -> None:
        super().__init__(feed, chart, ticker, alert, interval)
        self.last_seen = feed.price

    def poll(self) -> None:
        """One read. If the price is the last one seen, no screen is told."""
        price = self.feed.price
        if price == self.last_seen:
            return
        self.last_seen = price
        self.chart.add(price)
        self.ticker.show(price)
        self.alert.check(price)


def ten_seconds(feed: PriceFeed, readers: ChangeOnlyReaders) -> Iterator[int]:
    """Ten seconds of `PRICE_CHANGES`, with one poll every tenth of a second.

    The readers' `poll` is called here, not by their thread, so the spike always falls
    between the same two polls. Yields the number of each tenth, after its poll.
    """
    for tenth in range(1, 101):
        for price in PRICE_CHANGES.get(tenth, ()):
            feed.price = price
        readers.poll()
        yield tenth


def stage_three(second: float = 1.0) -> None:
    """Stage three: the screens poll ten times a second, and only the changes reach the chart.

    The thread starts, the price changes to 102 and then to 103, and the thread stops.
    `second` is how long one second lasts.
    """
    feed = PriceFeed(100)
    chart, ticker, alert = Chart(), Ticker(), PriceAlert(105)
    readers = ChangeOnlyReaders(feed, chart, ticker, alert, interval=second / 10)
    header = "Stage three, the screens poll ten times a second:"
    readers.start()
    time.sleep(0.25 * second)
    feed.price = 102
    time.sleep(0.3 * second)
    print(screens(header, chart, ticker, alert))
    feed.price = 103
    time.sleep(0.3 * second)
    print(screens(header, chart, ticker, alert))
    readers.stop()


def fast_spike() -> None:
    """Stage three meets a fast spike: three changes seen, no alert, and 100 reads."""
    feed = PriceFeed(100)
    chart, ticker, missed = Chart(), Ticker(), PriceAlert(105)
    readers = ChangeOnlyReaders(feed, chart, ticker, missed)
    reads_before = feed.reads
    for tenth in ten_seconds(feed, readers):
        if tenth in PRICE_CHANGES:
            print(screens(f"Stage three, ten polls a second, poll {tenth}:",
                          chart, ticker, missed))
    print(f"Reads in ten seconds: {feed.reads - reads_before}")
