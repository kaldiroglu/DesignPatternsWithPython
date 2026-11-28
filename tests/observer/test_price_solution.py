"""The price feed with listeners: every change reaches every listener, at the moment it
happens.
"""

import typing

from printed import by, tidy_code_of

from dev.kaldiroglu.observer.price import solution
from dev.kaldiroglu.observer.price.solution import (
    Chart,
    PriceAlert,
    PriceChange,
    PriceFeed,
    PriceListener,
    Ticker,
)

SCREENS = (Chart, Ticker, PriceAlert)
LISTENERS = ("Listeners: chart [102, 106, 100, 103], alert fired: True, ticker ACME 103 up, "
             "lambda [100->102, 102->106, 106->100, 100->103]")


def test_listeners_see_every_change() -> None:
    """with listeners the chart shows 102, 106, 100, 103, and the alert at 105 fires"""
    feed = PriceFeed("ACME", 100)
    chart, ticker, alert = Chart(), Ticker(), PriceAlert(105)
    for screen in (chart, ticker, alert):
        feed.subscribe(screen)

    prices = [102, 106, 100, 103]
    for price in prices:
        feed.price = price

    assert chart.points == prices
    assert len(chart.points) == len(prices), "told about all four changes"
    assert alert.fired
    assert ticker.shown == "ACME 103 up"


def test_a_lambda_listens() -> None:
    """a lambda can listen, and it logs every change from the old price to the new one"""
    assert typing.get_protocol_members(PriceListener) == {"__call__"}

    feed = PriceFeed("ACME", 100)
    log: list[str] = []
    listener = lambda change: log.append(f"{change.old_price}->{change.new_price}")  # noqa: E731
    assert isinstance(listener, PriceListener)
    feed.subscribe(listener)
    for price in (102, 106, 100, 103):
        feed.price = price

    assert log == ["100->102", "102->106", "106->100", "100->103"]


def test_no_change_no_notification() -> None:
    """an unchanged price tells nobody"""
    feed = PriceFeed("ACME", 100)
    chart = Chart()
    feed.subscribe(chart)

    feed.price = 100

    assert chart.points == []


def test_unsubscribe() -> None:
    """a listener can stop listening while the program runs"""
    feed = PriceFeed("ACME", 100)
    chart = Chart()
    feed.subscribe(chart)
    feed.price = 101
    feed.unsubscribe(chart)
    feed.price = 102

    assert chart.points == [101]


def test_unsubscribe_during_notification() -> None:
    """a listener that unsubscribes while it is being told does not break the loop"""
    feed = PriceFeed("ACME", 100)
    chart = Chart()

    def once(change: PriceChange) -> None:
        feed.unsubscribe(once)

    feed.subscribe(once)
    feed.subscribe(chart)

    feed.price = 101
    feed.price = 102

    assert chart.points == [101, 102]


def test_the_subject_is_consistent_when_it_notifies() -> None:
    """the price is set before the listeners are told"""
    feed = PriceFeed("ACME", 100)
    seen: list[int] = []
    feed.subscribe(lambda change: seen.append(feed.price))

    feed.price = 104

    assert seen == [104]


def test_the_feed_knows_only_the_listener_type() -> None:
    """the feed knows only PriceListener, and no listener reads the feed"""
    assert typing.get_type_hints(PriceFeed)["_listeners"] == list[PriceListener]
    feed_types = set(typing.get_type_hints(PriceFeed).values())
    feed_code = tidy_code_of(PriceFeed)
    for screen in SCREENS:
        assert screen not in feed_types
        assert screen.__name__ not in feed_code, screen.__name__

    for screen in SCREENS:
        listener = screen(105) if screen is PriceAlert else screen()
        assert isinstance(listener, PriceListener)
        assert PriceListener not in screen.__mro__, "a screen does not inherit the protocol"
        assert PriceFeed not in typing.get_type_hints(screen).values(), screen.__name__
        assert not any(isinstance(value, PriceFeed) for value in vars(listener).values())


# ------------------------------------------------------------------ the runs


def test_the_two_ways_run() -> None:
    """the two-ways run prints 100 reads and no alert for polling, and every change and the
    alert for listeners
    """
    assert by(solution.two_ways) == [
        "Polling:   chart [102, 100, 103], alert fired: False, reads 100",
        LISTENERS,
    ]


def test_the_listeners_run() -> None:
    """the listeners run prints every change, the alert, the ticker and the lambda's log"""
    assert by(solution.listeners) == [LISTENERS]
