"""The order of the decorators, measured: the same classes with the same settings, nested
in two orders, are two different programs.

Each run builds both chains from fresh objects and prints what differs. Logging around the
retry, timing around the cache and the rate limiter around the cache each give a different
number. Caching and retrying give the same number in either order, because a failure is
never stored: the order of each pair must be checked, not assumed.
"""

from datetime import timedelta

from dev.kaldiroglu.decorator.middleware.classic import (
    TTL,
    CachingPriceFeed,
    LoggingPriceFeed,
    RateLimitingPriceFeed,
    RetryingPriceFeed,
    TimingPriceFeed,
)
from dev.kaldiroglu.decorator.middleware.console import section
from dev.kaldiroglu.decorator.middleware.domain import (
    CallLog,
    Metrics,
    SimulatedRemotePriceFeed,
    manual_clock,
)

SKU = "SKU-200"


def logging_order() -> None:
    """Logging outside the retry tells one story; inside, it records every attempt."""
    section("order matters: logging inside or outside the retry")

    supplier_a = SimulatedRemotePriceFeed(manual_clock()).fail_next(1)
    outside_log = CallLog()
    LoggingPriceFeed(RetryingPriceFeed(supplier_a, 3), outside_log, "orders").quote_for(SKU)

    supplier_b = SimulatedRemotePriceFeed(manual_clock()).fail_next(1)
    inside_log = CallLog()
    RetryingPriceFeed(LoggingPriceFeed(supplier_b, inside_log, "orders"), 3).quote_for(SKU)

    print(f"  Logging(Retrying(feed)) : {len(outside_log)} log lines — one request, one story; "
          "the failure is invisible")
    print(f"  Retrying(Logging(feed)) : {len(inside_log)} log lines — every attempt is logged, "
          "including the one that failed")
    print(f"  Both made {supplier_a.call_count} supplier calls. Same classes,")
    print("  same settings, different observable behavior — decided by parentheses.")


def timing_order() -> None:
    """Timing outside the cache measures the caller's wait; inside, the supplier's cost."""
    section("order matters: timing inside or outside the cache")

    clock_c = manual_clock()
    outer_metrics = Metrics()
    timing_outside = TimingPriceFeed(
        CachingPriceFeed(SimulatedRemotePriceFeed(clock_c), clock_c, TTL), clock_c, outer_metrics)
    timing_outside.quote_for(SKU)
    timing_outside.quote_for(SKU)

    clock_d = manual_clock()
    inner_metrics = Metrics()
    timing_inside = CachingPriceFeed(
        TimingPriceFeed(SimulatedRemotePriceFeed(clock_d), clock_d, inner_metrics), clock_d, TTL)
    timing_inside.quote_for(SKU)
    timing_inside.quote_for(SKU)

    print(f"  Timing(Caching(feed)) : {len(outer_metrics)} samples — what the caller waited for, "
          "cache hits included")
    print(f"  Caching(Timing(feed)) : {len(inner_metrics)} sample  — what the supplier itself "
          "cost, hits never reach it")
    print("  Both are useful numbers. They are different numbers, and the chain picks.")


def cache_retry_order() -> None:
    """The pair whose order changes nothing, which is why each pair needs its own check."""
    section("and sometimes the order does not matter — check, do not assume")

    clock_e = manual_clock()
    supplier_e = SimulatedRemotePriceFeed(clock_e).fail_next(1)
    cache_outside = CachingPriceFeed(RetryingPriceFeed(supplier_e, 3), clock_e, TTL)
    cache_outside.quote_for(SKU)
    cache_outside.quote_for(SKU)

    clock_f = manual_clock()
    supplier_f = SimulatedRemotePriceFeed(clock_f).fail_next(1)
    retry_outside = RetryingPriceFeed(CachingPriceFeed(supplier_f, clock_f, TTL), 3)
    retry_outside.quote_for(SKU)
    retry_outside.quote_for(SKU)

    print(f"  Caching(Retrying(feed)) : {supplier_e.call_count} supplier calls")
    print(f"  Retrying(Caching(feed)) : {supplier_f.call_count} supplier calls")
    print("  Identical — because failures are not cached, so a retry that passes")
    print("  back through the cache finds nothing there and goes on to the supplier.")
    print("  Ordering is something you reason about per pair, not a blanket rule.")


def rate_limit_placement() -> None:
    """Does a cache hit spend quota? Only when the limiter sits outside the cache."""
    section("order matters again: does a cache hit spend quota?")
    one_hour = timedelta(hours=1)

    clock = manual_clock()
    limiter_outside = RateLimitingPriceFeed(
        CachingPriceFeed(SimulatedRemotePriceFeed(clock), clock, TTL), clock, 10, one_hour)
    for _ in range(3):
        limiter_outside.quote_for(SKU)

    clock2 = manual_clock()
    limiter_inside = RateLimitingPriceFeed(SimulatedRemotePriceFeed(clock2), clock2, 10, one_hour)
    quota_spent_on_misses = CachingPriceFeed(limiter_inside, clock2, TTL)
    for _ in range(3):
        quota_spent_on_misses.quote_for(SKU)

    print(f"  RateLimit(Cache(feed)) : {limiter_outside.calls_in_window} of the quota used for "
          "3 requests — cache hits count against it")
    print(f"  Cache(RateLimit(feed)) : {limiter_inside.calls_in_window} of the quota used for "
          "3 requests — only real calls count")
    print("  The supplier's contract limits calls to the supplier, so the second is right.")
