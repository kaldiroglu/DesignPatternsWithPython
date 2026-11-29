"""A chain of decorators is a sequence, not a set. The same decorators with the same settings
in another order are another program, and nothing in the types says so.

The last test matters as much as the others: sometimes the order changes nothing, and the
way to know is to check.
"""

from datetime import timedelta

from printed import by

from dev.kaldiroglu.decorator.middleware import ordering
from dev.kaldiroglu.decorator.middleware.classic import (
    CachingPriceFeed,
    LoggingPriceFeed,
    RateLimitingPriceFeed,
    RetryingPriceFeed,
    TimingPriceFeed,
)
from dev.kaldiroglu.decorator.middleware.domain import (
    CallLog,
    Metrics,
    SimulatedRemotePriceFeed,
    manual_clock,
)

SKU = "SKU-200"
TTL = timedelta(seconds=60)


def _supplier() -> SimulatedRemotePriceFeed:
    """A supplier on a clock of its own, so two chains never share time or calls."""
    return SimulatedRemotePriceFeed(manual_clock())


def test_logging_around_the_retry() -> None:
    """logging outside the retry hides the failure; inside, it shows every attempt"""
    supplier_a, supplier_b = _supplier().fail_next(1), _supplier().fail_next(1)
    outside, inside = CallLog(), CallLog()

    LoggingPriceFeed(RetryingPriceFeed(supplier_a, 3), outside, "orders").quote_for(SKU)
    RetryingPriceFeed(LoggingPriceFeed(supplier_b, inside, "orders"), 3).quote_for(SKU)

    assert (len(outside), len(inside)) == (2, 4)
    assert (supplier_a.call_count, supplier_b.call_count) == (2, 2)


def test_timing_around_the_cache() -> None:
    """timing outside the cache measures the caller's wait; inside, the supplier's latency"""
    clock_a, clock_b = manual_clock(), manual_clock()
    outer, inner = Metrics(), Metrics()
    timing_outside = TimingPriceFeed(
        CachingPriceFeed(SimulatedRemotePriceFeed(clock_a), clock_a, TTL), clock_a, outer)
    timing_inside = CachingPriceFeed(
        TimingPriceFeed(SimulatedRemotePriceFeed(clock_b), clock_b, inner), clock_b, TTL)

    for feed in (timing_outside, timing_inside):
        feed.quote_for(SKU)
        feed.quote_for(SKU)

    assert [sample.elapsed for sample in outer.samples] == [timedelta(milliseconds=200),
                                                            timedelta(0)]
    assert [sample.elapsed for sample in inner.samples] == [timedelta(milliseconds=200)]


def test_a_rate_limiter_around_the_cache() -> None:
    """a rate limiter outside the cache spends its quota on cache hits; inside, it does not"""
    clock_a, clock_b = manual_clock(), manual_clock()
    supplier_a, supplier_b = SimulatedRemotePriceFeed(clock_a), SimulatedRemotePriceFeed(clock_b)
    limiter_outside = RateLimitingPriceFeed(CachingPriceFeed(supplier_a, clock_a, TTL),
                                            clock_a, 10, timedelta(hours=1))
    limiter_inside = RateLimitingPriceFeed(supplier_b, clock_b, 10, timedelta(hours=1))
    cache_outside = CachingPriceFeed(limiter_inside, clock_b, TTL)

    for _ in range(3):
        limiter_outside.quote_for(SKU)
        cache_outside.quote_for(SKU)

    assert limiter_outside.calls_in_window == 3  # three requests, three counted
    assert limiter_inside.calls_in_window == 1   # three requests, one real call
    assert (supplier_a.call_count, supplier_b.call_count) == (1, 1)


def test_cache_and_retry_happen_to_agree() -> None:
    """and sometimes the order changes nothing: cache and retry, here"""
    clock_a, clock_b = manual_clock(), manual_clock()
    supplier_a = SimulatedRemotePriceFeed(clock_a).fail_next(1)
    supplier_b = SimulatedRemotePriceFeed(clock_b).fail_next(1)
    cache_outside = CachingPriceFeed(RetryingPriceFeed(supplier_a, 3), clock_a, TTL)
    retry_outside = RetryingPriceFeed(CachingPriceFeed(supplier_b, clock_b, TTL), 3)

    for feed in (cache_outside, retry_outside):
        feed.quote_for(SKU)
        feed.quote_for(SKU)

    assert (supplier_a.call_count, supplier_b.call_count) == (2, 2)


# What the runs print


def test_ordering_logging_order_prints_the_slide() -> None:
    """logging outside and inside the retry"""
    assert by(ordering.logging_order) == [
        "",
        "--- order matters: logging inside or outside the retry ------------------",
        "  Logging(Retrying(feed)) : 2 log lines — "
        "one request, one story; the failure is invisible",
        "  Retrying(Logging(feed)) : 4 log lines — every "
        "attempt is logged, including the one that failed",
        "  Both made 2 supplier calls. Same classes,",
        "  same settings, different observable behavior — decided by parentheses.",
    ]


def test_ordering_timing_order_prints_the_slide() -> None:
    """timing outside and inside the cache"""
    assert by(ordering.timing_order) == [
        "",
        "--- order matters: timing inside or outside the cache -------------------",
        "  Timing(Caching(feed)) : 2 samples — what the caller waited for, cache hits included",
        "  Caching(Timing(feed)) : 1 sample  — what the supplier itself cost, hits never reach it",
        "  Both are useful numbers. They are different numbers, and the chain picks.",
    ]


def test_ordering_cache_retry_order_prints_the_slide() -> None:
    """cache and retry, in both orders"""
    assert by(ordering.cache_retry_order) == [
        "",
        "--- and sometimes the order does not matter — check, do not assume ------",
        "  Caching(Retrying(feed)) : 2 supplier calls",
        "  Retrying(Caching(feed)) : 2 supplier calls",
        "  Identical — because failures are not cached, so a retry that passes",
        "  back through the cache finds nothing there and goes on to the supplier.",
        "  Ordering is something you reason about per pair, not a blanket rule.",
    ]


def test_ordering_rate_limit_placement_prints_the_slide() -> None:
    """the rate limiter outside and inside the cache"""
    assert by(ordering.rate_limit_placement) == [
        "",
        "--- order matters again: does a cache hit spend quota? ------------------",
        "  RateLimit(Cache(feed)) : 3 of the quota "
        "used for 3 requests — cache hits count against it",
        "  Cache(RateLimit(feed)) : 1 of the quota used for 3 requests — only real calls count",
        "  The supplier's contract limits calls to the supplier, so the second is right.",
    ]
