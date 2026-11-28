"""Stage two: the readers poll the feed.

An improvement on stage one: the feed knows nobody, and a new reader needs no change to
the feed. `PollingReaders` is a thread: it wakes up every second, and each reader asks for
the price. A new reader is still an edit to this class.

What it costs: a change is seen only at the next poll, so readers are late; most polls
find the same price; and a change that is undone before the next poll is never seen.
"""

import threading
import time

from dev.kaldiroglu.observer.price.common import Chart, PriceAlert, PriceFeed, Ticker, screens


class PollingReaders(threading.Thread):
    """Stage two: a thread that polls the feed every `interval` seconds for the three screens.

    It polls at once when it starts, then after each interval, until `stop` is called.
    """

    def __init__(self, feed: PriceFeed, chart: Chart, ticker: Ticker, alert: PriceAlert,
                 interval: float = 1.0) -> None:
        super().__init__(daemon=True)
        self.feed = feed
        self.chart = chart
        self.ticker = ticker
        self.alert = alert
        self.interval = interval
        self._stopping = threading.Event()

    def run(self) -> None:
        """Polls, then waits one interval, until the thread is asked to stop."""
        while True:
            self.poll()
            if self._stopping.wait(self.interval):
                return

    def stop(self) -> None:
        """Asks the thread to stop, and waits until it has."""
        self._stopping.set()
        self.join()

    def poll(self) -> None:
        """Each screen reads the price for itself: three reads."""
        self.chart.add(self.feed.price)
        self.ticker.show(self.feed.price)
        self.alert.check(self.feed.price)


def stage_two(second: float = 1.0) -> None:
    """Stage two: the screens poll every second; three polls in 2.5 seconds.

    The thread polls at 0, 1 and 2 seconds, and this function prints what every screen has
    half a second after each poll. The price changes to 102 before the third poll. `second`
    is how long one second lasts; a test makes it shorter.
    """
    feed = PriceFeed(100)
    chart, ticker, alert = Chart(), Ticker(), PriceAlert(105)
    polling = PollingReaders(feed, chart, ticker, alert, interval=second)
    header = "Stage two, the screens poll every second:"
    polling.start()
    time.sleep(0.5 * second)
    print(screens(header, chart, ticker, alert))
    time.sleep(second)
    print(screens(header, chart, ticker, alert))
    feed.price = 102
    time.sleep(second)
    print(screens(header, chart, ticker, alert))
    polling.stop()
