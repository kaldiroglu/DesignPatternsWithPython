"""The three designs without the pattern: the feed calls every screen, the screens poll, and
the screens poll often and act only on a change.
"""

import threading
import typing

from printed import by

from dev.kaldiroglu.observer.price import change_only, direct, polling
from dev.kaldiroglu.observer.price.change_only import ChangeOnlyReaders, ten_seconds
from dev.kaldiroglu.observer.price.common import Chart, PriceAlert, PriceFeed, Ticker
from dev.kaldiroglu.observer.price.direct import DirectPriceFeed
from dev.kaldiroglu.observer.price.polling import PollingReaders

SCREENS = {Chart, Ticker, PriceAlert}


def _screens(header: str, chart: str, ticker: int, fired: bool) -> list[str]:
    return [header, f"chart {chart}", f"ticker shows {ticker}", f"alert fired: {fired}", ""]


def test_the_feed_calls_every_screen() -> None:
    """stage one sees every price, but the feed knows every screen by class"""
    chart, ticker, alert = Chart(), Ticker(), PriceAlert(105)
    feed = DirectPriceFeed(chart, ticker, alert)

    for price in (102, 106, 100, 103):
        feed.price = price

    assert chart.points == [102, 106, 100, 103]
    assert ticker.shown == 103
    assert alert.fired
    assert SCREENS <= set(typing.get_type_hints(DirectPriceFeed).values())


def test_the_screens_poll() -> None:
    """stage two: the feed knows nobody, and most polls find the same price"""
    feed = PriceFeed(100)
    chart = Chart()
    readers = PollingReaders(feed, chart, Ticker(), PriceAlert(105))

    readers.poll()
    readers.poll()
    feed.price = 102
    readers.poll()

    assert chart.points == [100, 100, 102], "the chart draws the same price again"
    assert all(type(value) is int for value in vars(feed).values()), (
        "the feed holds only numbers")


def test_a_new_screen_is_an_edit_to_the_readers() -> None:
    """stages two and three: the reader classes hold every screen, so a new screen is an
    edit to them
    """
    for readers_class in (PollingReaders, ChangeOnlyReaders):
        readers = readers_class(PriceFeed(100), Chart(), Ticker(), PriceAlert(105))
        held = {type(value) for value in vars(readers).values()}
        assert SCREENS <= held, readers_class.__name__


def test_stage_three_misses_the_spike() -> None:
    """stage three: 100 reads, four changes, three of them seen, and the alert at 105 never
    fires
    """
    feed = PriceFeed(100)
    chart, ticker, alert = Chart(), Ticker(), PriceAlert(105)
    readers = ChangeOnlyReaders(feed, chart, ticker, alert)
    reads_before = feed.reads

    tenths = list(ten_seconds(feed, readers))

    assert len(tenths) == 100
    assert feed.reads - reads_before == len(tenths), "one read per poll"
    changes = [price for prices in change_only.PRICE_CHANGES.values() for price in prices]
    assert changes == [102, 106, 100, 103]
    assert chart.points == [102, 100, 103], "three of the four changes are seen"
    assert 106 not in chart.points
    assert not alert.fired
    assert ticker.shown == 103


def test_an_unchanged_price_costs_one_read() -> None:
    """stage three: an unchanged price costs one read and no work"""
    feed = PriceFeed(100)
    chart = Chart()
    readers = ChangeOnlyReaders(feed, chart, Ticker(), PriceAlert(105))
    reads_before = feed.reads

    readers.poll()

    assert feed.reads - reads_before == 1
    assert chart.points == []


def test_the_readers_are_threads() -> None:
    """the readers of stages two and three are threads, and stop when asked"""
    assert issubclass(PollingReaders, threading.Thread)
    assert issubclass(ChangeOnlyReaders, threading.Thread)

    readers = ChangeOnlyReaders(PriceFeed(100), Chart(), Ticker(), PriceAlert(105))
    readers.start()
    readers.stop()
    assert not readers.is_alive()


# ------------------------------------------------------------------ the runs


def test_the_stage_one_run() -> None:
    """stage one's run prints the screens after each price, and the alert fires on 106"""
    lines = by(direct.stage_one)

    assert len(lines) == 4 * 5, "four prices, five lines each"
    assert lines[3] == "alert fired: False", "102 is under the limit"
    assert lines[8] == "alert fired: True", "106 is over the limit"
    assert lines[15:] == _screens("Stage one, the feed calls every screen:",
                                  "[102, 106, 100, 103]", 103, True)


def test_the_stage_two_run() -> None:
    """stage two's run: the thread polls three times, and each screen shows what it got"""
    header = "Stage two, the screens poll every second:"

    lines = by(lambda: polling.stage_two(second=0.2))

    assert lines == [
        *_screens(header, "[100]", 100, False),
        *_screens(header, "[100, 100]", 100, False),
        *_screens(header, "[100, 100, 102]", 102, False),
    ]


def test_the_stage_three_run() -> None:
    """stage three's run: the thread polls ten times a second, and only the changes reach
    the chart
    """
    header = "Stage three, the screens poll ten times a second:"

    assert by(change_only.stage_three) == [
        *_screens(header, "[102]", 102, False),
        *_screens(header, "[102, 103]", 103, False),
    ]


def test_the_fast_spike_run() -> None:
    """the fast-spike run prints each screen after each change seen, no alert, and 100 reads"""
    assert by(change_only.fast_spike) == [
        *_screens("Stage three, ten polls a second, poll 20:", "[102]", 102, False),
        *_screens("Stage three, ten polls a second, poll 55:", "[102, 100]", 100, False),
        *_screens("Stage three, ten polls a second, poll 80:", "[102, 100, 103]", 103, False),
        "Reads in ten seconds: 100",
    ]
