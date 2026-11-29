"""Each decorator of the price feed on its own. Being testable alone is the practical gain of
the pattern: none of these tests can be written against the flagged class, because there is
no way to have only one of its concerns.
"""

import re
from datetime import timedelta

import pytest
from printed import by, tidy_code_of

from dev.kaldiroglu.decorator.middleware import classic
from dev.kaldiroglu.decorator.middleware.classic import (
    CachingPriceFeed,
    LoggingPriceFeed,
    PriceFeedDecorator,
    RateLimitingPriceFeed,
    RetryingPriceFeed,
    TimingPriceFeed,
    concrete_decorators,
)
from dev.kaldiroglu.decorator.middleware.domain import (
    CONCERNS,
    CallLog,
    FeedUnavailableError,
    ManualClock,
    Metrics,
    PriceFeed,
    RateLimitExceededError,
    SimulatedRemotePriceFeed,
    UnknownSkuError,
    VendorPriceFeed,
    manual_clock,
)

SKU = "SKU-200"
TTL = timedelta(seconds=60)


@pytest.fixture
def clock() -> ManualClock:
    return manual_clock()


@pytest.fixture
def supplier(clock: ManualClock) -> SimulatedRemotePriceFeed:
    return SimulatedRemotePriceFeed(clock)


def test_logging(supplier: SimulatedRemotePriceFeed) -> None:
    """logging: records the request and the result, and raises the failure again"""
    log = CallLog()
    feed = LoggingPriceFeed(supplier, log, "orders")

    feed.quote_for(SKU)
    assert len(log) == 2
    assert "asking for SKU-200" in log.lines[0]

    with pytest.raises(UnknownSkuError):
        feed.quote_for("SKU-NOPE")
    assert "failed" in log.lines[3]


def test_timing(clock: ManualClock, supplier: SimulatedRemotePriceFeed) -> None:
    """timing: measures the call, failures included"""
    metrics = Metrics()
    feed = TimingPriceFeed(supplier, clock, metrics)

    feed.quote_for(SKU)
    assert metrics.samples[0].elapsed == timedelta(milliseconds=200)

    with pytest.raises(UnknownSkuError):
        feed.quote_for("SKU-NOPE")
    assert len(metrics) == 2  # the failure was timed too: it is recorded in a `finally`


def test_retry_tries_again(supplier: SimulatedRemotePriceFeed) -> None:
    """retry: tries again on a failure worth trying again"""
    supplier.fail_next(2)

    assert str(RetryingPriceFeed(supplier, 3).quote_for(SKU).amount) == "249.00"
    assert supplier.call_count == 3


def test_retry_gives_up(supplier: SimulatedRemotePriceFeed) -> None:
    """retry: gives up after the last attempt"""
    supplier.fail_next(5)

    with pytest.raises(FeedUnavailableError):
        RetryingPriceFeed(supplier, 3).quote_for(SKU)
    assert supplier.call_count == 3


def test_retry_does_not_retry_what_cannot_succeed(supplier: SimulatedRemotePriceFeed) -> None:
    """retry: an unknown item is tried once, not three times"""
    with pytest.raises(UnknownSkuError):
        RetryingPriceFeed(supplier, 3).quote_for("SKU-NOPE")
    assert supplier.call_count == 1


def test_cache_hit_and_expiry(clock: ManualClock, supplier: SimulatedRemotePriceFeed) -> None:
    """cache: serves from memory until the entry expires"""
    feed = CachingPriceFeed(supplier, clock, TTL)

    feed.quote_for(SKU)
    feed.quote_for(SKU)
    assert (supplier.call_count, feed.hits) == (1, 1)

    clock.advance(timedelta(seconds=61))
    feed.quote_for(SKU)
    assert (supplier.call_count, feed.misses) == (2, 2)


def test_cache_time_limit_boundary(clock: ManualClock,
                                   supplier: SimulatedRemotePriceFeed) -> None:
    """cache: an entry is used until the time limit, and not at the limit itself"""
    feed = CachingPriceFeed(supplier, clock, TTL)
    tick = timedelta(microseconds=1)  # the smallest step a datetime can take

    feed.quote_for(SKU)  # a miss; the entry is stored now
    clock.advance(TTL - tick)
    feed.quote_for(SKU)  # one tick before the limit: a hit
    assert (supplier.call_count, feed.hits, feed.misses) == (1, 1, 1)

    clock.advance(tick)
    feed.quote_for(SKU)  # exactly at the limit: a miss
    assert (supplier.call_count, feed.hits, feed.misses) == (2, 1, 2)


def test_failures_are_not_cached(clock: ManualClock, supplier: SimulatedRemotePriceFeed) -> None:
    """cache: a failure is not stored, so the next caller gets a fresh attempt"""
    supplier.fail_next(1)
    feed = CachingPriceFeed(supplier, clock, TTL)

    with pytest.raises(FeedUnavailableError):
        feed.quote_for(SKU)
    assert str(feed.quote_for(SKU).amount) == "249.00"
    assert supplier.call_count == 2


def test_rate_limit(clock: ManualClock, supplier: SimulatedRemotePriceFeed) -> None:
    """rate limit: refuses past the quota, and allows calls again after the window"""
    feed = RateLimitingPriceFeed(supplier, clock, 2, timedelta(seconds=1))

    feed.quote_for(SKU)
    feed.quote_for(SKU)
    with pytest.raises(RateLimitExceededError):
        feed.quote_for(SKU)
    assert supplier.call_count == 2

    clock.advance(timedelta(seconds=2))
    feed.quote_for(SKU)
    assert supplier.call_count == 3


def test_decorators_nest_without_limit(clock: ManualClock,
                                       supplier: SimulatedRemotePriceFeed) -> None:
    """a decorated feed is still a PriceFeed, so decorators nest without limit"""
    feed = TimingPriceFeed(
        LoggingPriceFeed(
            CachingPriceFeed(
                RetryingPriceFeed(supplier, 3), clock, TTL),
            CallLog(), "orders"),
        clock, Metrics())

    assert isinstance(feed, PriceFeed)
    assert str(feed.quote_for(SKU).amount) == "249.00"


def test_decoration_works_on_a_final_class(clock: ManualClock) -> None:
    """decoration works on the final vendor class, where subclassing cannot"""
    vendor = VendorPriceFeed()
    log = CallLog()
    decorated = CachingPriceFeed(LoggingPriceFeed(vendor, log, "vendor"), clock, TTL)

    decorated.quote_for("SKU-999")
    decorated.quote_for("SKU-999")

    assert vendor.call_count == 1  # logging and caching added to a class nobody can change
    assert len(log) == 2


def test_the_same_chain_wraps_any_supplier(clock: ManualClock,
                                           supplier: SimulatedRemotePriceFeed) -> None:
    """the same chain wraps any supplier, however it gets its prices"""
    vendor = VendorPriceFeed()
    vendor_log, remote_log = CallLog(), CallLog()
    decorated_vendor = CachingPriceFeed(LoggingPriceFeed(vendor, vendor_log, "vendor"),
                                        clock, TTL)
    decorated_remote = CachingPriceFeed(LoggingPriceFeed(supplier, remote_log, "remote"),
                                        clock, TTL)

    for _ in range(2):
        assert str(decorated_vendor.quote_for("SKU-999").amount) == "42.00"
        assert str(decorated_remote.quote_for(SKU).amount) == "249.00"

    assert (vendor.call_count, supplier.call_count) == (1, 1)
    assert (len(vendor_log), len(remote_log)) == (2, 2)


def test_the_place_of_logging_decides_what_it_sees(clock: ManualClock) -> None:
    """logging inside the cache sees one call; logging outside it sees both requests"""
    vendor = VendorPriceFeed()
    inside, outside = CallLog(), CallLog()
    cache_outside = CachingPriceFeed(LoggingPriceFeed(vendor, inside, "vendor"), clock, TTL)
    log_outside = LoggingPriceFeed(CachingPriceFeed(vendor, clock, TTL), outside, "vendor")

    for feed in (cache_outside, log_outside):
        feed.quote_for("SKU-999")
        feed.quote_for("SKU-999")

    assert len(inside) == 2   # asking and got, for the one call that reached it
    assert len(outside) == 4  # two lines for each of the two requests


def test_the_decorated_feed_is_another_object(supplier: SimulatedRemotePriceFeed) -> None:
    """GoF consequence 3 (a decorator and its component aren't identical): the decorated
    feed is not the feed"""
    decorated = RetryingPriceFeed(supplier, 3)

    assert decorated is not supplier
    assert isinstance(decorated, RetryingPriceFeed)
    assert not isinstance(decorated, SimulatedRemotePriceFeed)


def test_retry_refuses_fewer_than_one_attempt(supplier: SimulatedRemotePriceFeed) -> None:
    """retry: a retrying decorator must make at least one attempt"""
    with pytest.raises(ValueError, match="at least 1"):
        RetryingPriceFeed(supplier, 0)


def test_one_concrete_decorator_for_each_concern() -> None:
    """five ConcreteDecorators and one base class cover the five concerns, counted from the
    module"""
    assert len(concrete_decorators()) == len(CONCERNS) == 5
    assert all(PriceFeedDecorator in cls.__mro__ for cls in concrete_decorators())


def test_only_the_cache_and_the_retry_choose_how_often_to_forward() -> None:
    """a decorator need not forward exactly once: the cache returns before forwarding on a
    hit, and the retry forwards inside a loop"""
    assert "return entry.quote" in tidy_code_of(CachingPriceFeed.quote_for)
    assert "for _ in range(self._max_attempts):" in tidy_code_of(RetryingPriceFeed.quote_for)
    for once in (LoggingPriceFeed, TimingPriceFeed, RateLimitingPriceFeed):
        code = tidy_code_of(once.quote_for)
        assert code.count("self.inner.quote_for(sku)") == 1, once
        assert not re.search(r"^\s*(for|while) ", code, re.MULTILINE), once


# What the runs print


def test_classic_classic_chain_prints_the_slide() -> None:
    """the classic run: 2 supplier calls and 4 log lines"""
    assert by(classic.classic_chain) == [
        "",
        "--- the same behavior, assembled from five independent decorators -------",
        "  supplier calls : 2  (1 retried failure, then a cache hit)",
        "  log lines      : 4",
        "  timed calls    : 2, slowest 400 ms",
        "  classes needed : 5 decorators + 1 base, for every combination and order",
    ]


def test_classic_vendor_feed_prints_the_slide() -> None:
    """the vendor run: 1 vendor call for 2 requests, and 2 log lines"""
    assert by(classic.vendor_feed) == [
        "",
        "--- decorating a class you are not allowed to subclass ------------------",
        "  vendor calls: 1 for 2 requests, with logging and caching added",
        "  log lines   : 2 (logging is inside the cache, so it saw one call)",
        "  subclassing was never an option here — decoration did not need one",
    ]
