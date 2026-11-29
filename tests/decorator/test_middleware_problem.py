"""The three naive designs of the price feed work. Every test that runs a request passes,
and that is the point: an argument for the pattern is worth nothing if the alternatives were
not given a fair hearing. The other tests measure what each design costs.
"""

import inspect
from datetime import timedelta
from itertools import permutations, product

import pytest
from printed import by, held_by

from dev.kaldiroglu.decorator.middleware import copy_paste, flags, subclasses
from dev.kaldiroglu.decorator.middleware.copy_paste import CopyPasteOrderService
from dev.kaldiroglu.decorator.middleware.domain import (
    CONCERNS,
    CallLog,
    Metrics,
    PriceFeed,
    RateLimitExceededError,
    SimulatedRemotePriceFeed,
    VendorPriceFeed,
    manual_clock,
)
from dev.kaldiroglu.decorator.middleware.flags import FlaggedPriceFeed, flag_names
from dev.kaldiroglu.decorator.middleware.subclasses import (
    BasicPriceFeed,
    CachingRetryingLoggingPriceFeed,
    LoggingPriceFeed,
    RetryingLoggingPriceFeed,
    RetryingPriceFeed,
    classes_for_every_order,
)

SKU = "SKU-200"
TTL = timedelta(seconds=60)


def _flagged(metrics: Metrics, **switches: bool) -> FlaggedPriceFeed:
    """A flagged feed over a fresh supplier and clock, with the given switches."""
    clock = manual_clock()
    return FlaggedPriceFeed(SimulatedRemotePriceFeed(clock), clock, **switches,
                            log=CallLog(), metrics=metrics, max_attempts=1, cache_ttl=TTL,
                            rate_limit=10, rate_limit_window=timedelta(seconds=1))


# Design 1: copy-paste


def test_the_two_copies_have_drifted_apart() -> None:
    """copy-paste: both call sites work, and have already drifted apart"""
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    log = CallLog()
    service = CopyPasteOrderService(supplier, clock, log)

    supplier.fail_next(1)
    assert str(service.price_for_order(SKU).amount) == "249.00"
    order_lines = len(log)
    log.clear()
    supplier.fail_next(1)
    assert str(service.price_for_reorder("SKU-100").amount) == "19.90"
    reorder_lines = len(log)

    # Same job, same failure, and the reorder path never logged the failed attempt.
    assert (order_lines, reorder_lines) == (3, 2)


def test_the_reorder_cache_never_answers() -> None:
    """copy-paste: the reorder cache does nothing, because the time it was stored is not
    written"""
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    service = CopyPasteOrderService(supplier, clock, CallLog())

    service.price_for_reorder(SKU)
    service.price_for_reorder(SKU)
    assert supplier.call_count == 2

    clock.advance(timedelta(hours=5))  # not a matter of time: five hours later, still a miss
    service.price_for_reorder(SKU)
    assert supplier.call_count == 3

    # The order path, whose copy does write the time, caches correctly.
    supplier.reset_call_count()
    service.price_for_order("SKU-100")
    service.price_for_order("SKU-100")
    assert supplier.call_count == 1


# Design 2: flags


def test_the_flagged_feed_works() -> None:
    """flags: it works, one class with everything switched on"""
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    feed = FlaggedPriceFeed.fully_enabled(supplier, clock, CallLog(), Metrics())

    supplier.fail_next(1)
    feed.quote_for(SKU)
    feed.quote_for(SKU)

    assert supplier.call_count == 2  # one retried failure, then a cache hit


def test_one_flag_changes_what_another_concern_measures() -> None:
    """flags: turning caching off changes what the metrics mean"""
    off = dict(logging_enabled=False, retry_enabled=False, rate_limit_enabled=False)
    cached_metrics, uncached_metrics = Metrics(), Metrics()
    cached = _flagged(cached_metrics, **off, timing_enabled=True, caching_enabled=True)
    uncached = _flagged(uncached_metrics, **off, timing_enabled=True, caching_enabled=False)
    for feed in (cached, uncached):
        feed.quote_for(SKU)
        feed.quote_for(SKU)

    with_cache, without_cache = cached_metrics.samples, uncached_metrics.samples
    assert (len(with_cache), len(without_cache)) == (2, 2)
    assert with_cache[1].elapsed == timedelta(0)  # the second sample is a cache hit
    assert without_cache[1].elapsed == timedelta(milliseconds=200)


def test_the_switches_give_every_on_off_setting() -> None:
    """flags: the switches can be set in 2 ** 5 = 32 ways, counted from the constructor"""
    settings = set(product((False, True), repeat=len(flag_names())))

    assert len(flag_names()) == len(CONCERNS) == 5
    assert flags.configurations() == len(settings) == 32


def test_the_retry_loop_sits_inside_the_rate_limiter() -> None:
    """flags: the retry loop sits inside the rate limiter, so one slot buys three calls"""
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    feed = FlaggedPriceFeed(supplier, clock,
                            logging_enabled=False, timing_enabled=False, retry_enabled=True,
                            caching_enabled=False, rate_limit_enabled=True,
                            log=CallLog(), metrics=Metrics(), max_attempts=3, cache_ttl=TTL,
                            rate_limit=3, rate_limit_window=timedelta(minutes=1))

    for _ in range(3):
        supplier.fail_next(2)  # each request meets two outages before it is answered
        assert str(feed.quote_for(SKU).amount) == "249.00"
    with pytest.raises(RateLimitExceededError):
        feed.quote_for(SKU)

    # A limit of 3 let through three requests of three attempts each.
    assert supplier.call_count == 9


def test_the_constructor_takes_thirteen_parameters() -> None:
    """flags: the constructor is the design review, with thirteen parameters, five of them
    switches"""
    parameters = inspect.signature(FlaggedPriceFeed).parameters.values()

    assert len(parameters) == 13
    assert sum(parameter.annotation is bool for parameter in parameters) == 5


# Design 3: subclasses


def test_the_combination_class_works() -> None:
    """subclasses: the combination class works"""
    feed = CachingRetryingLoggingPriceFeed(manual_clock(), 3, CallLog(), TTL)

    feed.fail_next(1)
    feed.quote_for(SKU)
    feed.quote_for(SKU)

    assert feed.call_count == 2


@pytest.mark.parametrize(("concerns", "classes"), [(2, 4), (3, 15), (4, 64), (5, 325)])
def test_every_order_is_another_class(concerns: int, classes: int) -> None:
    """subclasses: the order is fixed in the class, so every subset in every order is a
    class; counted by listing the orders"""
    orders = [order for size in range(1, concerns + 1)
              for order in permutations(range(concerns), size)]

    assert classes_for_every_order(concerns) == len(orders) == classes


def test_without_order_there_would_be_31() -> None:
    """subclasses: if the order did not matter, five concerns would need 2 ** 5 - 1 = 31"""
    subsets = [chosen for chosen in product((False, True), repeat=len(CONCERNS)) if any(chosen)]

    assert len(subsets) == 31
    assert classes_for_every_order(len(CONCERNS)) == 325


def test_no_subclass_holds_a_price_feed() -> None:
    """subclasses: the supplier is the top of the hierarchy, so the final vendor class cannot
    take its place"""
    clock = manual_clock()
    feeds = [BasicPriceFeed(clock), LoggingPriceFeed(clock, CallLog()),
             RetryingPriceFeed(clock, 3), RetryingLoggingPriceFeed(clock, 3, CallLog()),
             CachingRetryingLoggingPriceFeed(clock, 3, CallLog(), TTL)]

    assert getattr(VendorPriceFeed, "__final__", False) is True
    assert BasicPriceFeed.__bases__ == (SimulatedRemotePriceFeed,)
    for feed in feeds:
        assert not any(isinstance(held, PriceFeed) for held in held_by(feed)), feed


def test_copy_paste_and_flags_work_on_the_final_vendor() -> None:
    """copy-paste and flags hold a feed, so both work on the final vendor class"""
    clock = manual_clock()
    vendor = VendorPriceFeed()

    CopyPasteOrderService(vendor, clock, CallLog()).price_for_order(SKU)
    FlaggedPriceFeed.fully_enabled(vendor, clock, CallLog(), Metrics()).quote_for(SKU)

    assert vendor.call_count == 2


# What the runs print


def test_copy_paste_copy_paste_prints_the_slide() -> None:
    """the copy-paste run: 3 log lines against 2, and the cache that never works"""
    assert by(copy_paste.copy_paste) == [
        "",
        "--- 1. cross-cutting code copied to each call site ----------------------",
        "  price_for_order logged   3 lines (retry included)",
        "  price_for_reorder logged 2 lines — the failure "
        "was never logged, because that line was not copied",
        "  the two methods now differ in retry count, logging, and whether",
        "  their cache works at all — the reorder copy never writes a timestamp",
    ]


def test_flags_flags_prints_the_slide() -> None:
    """the flags run: one supplier call for two requests, then the count of configurations"""
    assert by(flags.flags) == [
        "",
        "--- 2. one class, five boolean flags ------------------------------------",
        "  works: 1 supplier call for 2 requests",
        "  but: 5 booleans = 32 configurations, and the cache/retry order",
        "  is welded into one method that every concern has to share",
    ]


def test_flags_flags_rate_limit_prints_the_slide() -> None:
    """the rate-limit run: the fourth request refused, 3 counted and 9 supplier calls"""
    assert by(flags.flags_rate_limit) == [
        "",
        "--- a limit of three, with three attempts per request -------------------",
        "  fourth request  : refused",
        "  limiter counted : 3",
        "  supplier calls  : 9",
    ]


def test_subclasses_subclass_chain_prints_the_slide() -> None:
    """the subclass run: 2 supplier calls, and 325 classes for every order"""
    assert by(subclasses.subclass_chain) == [
        "",
        "--- 3. a subclass per combination ---------------------------------------",
        "  works: 2 supplier calls (1 failure retried, then cached)",
        "  but: the class name has to list its contents AND their order,",
        "  and covering 5 concerns in every order would take 325 classes",
    ]
