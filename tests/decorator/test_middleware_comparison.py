"""The naive designs and the pattern are worth comparing only if they do the same job. These
tests run one scenario through three of them and check that they agree, so that what
remains is a difference of design, not of behavior.
"""

from datetime import timedelta

from printed import by

from dev.kaldiroglu.decorator.middleware import (
    classic,
    copy_paste,
    every_design,
    flags,
    fluent,
    functional,
    ordering,
    subclasses,
)
from dev.kaldiroglu.decorator.middleware.classic import (
    CachingPriceFeed,
    LoggingPriceFeed,
    PriceFeedDecorator,
    RetryingPriceFeed,
    concrete_decorators,
)
from dev.kaldiroglu.decorator.middleware.domain import (
    CallLog,
    Metrics,
    SimulatedRemotePriceFeed,
    manual_clock,
)
from dev.kaldiroglu.decorator.middleware.flags import FlaggedPriceFeed, flag_names
from dev.kaldiroglu.decorator.middleware.subclasses import CachingRetryingLoggingPriceFeed

SKU = "SKU-200"
TTL = timedelta(seconds=60)


def _flagged() -> tuple[str, int]:
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    feed = FlaggedPriceFeed.fully_enabled(supplier, clock, CallLog(), Metrics())
    supplier.fail_next(1)
    amount = str(feed.quote_for(SKU).amount)
    feed.quote_for(SKU)
    return amount, supplier.call_count


def _subclassed() -> tuple[str, int]:
    feed = CachingRetryingLoggingPriceFeed(manual_clock(), 3, CallLog(), TTL)
    feed.fail_next(1)
    amount = str(feed.quote_for(SKU).amount)
    feed.quote_for(SKU)
    return amount, feed.call_count


def _decorated() -> tuple[str, int]:
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    feed = CachingPriceFeed(
        LoggingPriceFeed(RetryingPriceFeed(supplier, 3), CallLog(), "orders"), clock, TTL)
    supplier.fail_next(1)
    amount = str(feed.quote_for(SKU).amount)
    feed.quote_for(SKU)
    return amount, supplier.call_count


def test_the_three_designs_agree() -> None:
    """flags, subclasses and decorators give the same quote from the same supplier calls"""
    assert _flagged() == _subclassed() == _decorated() == ("249.00", 2)


def test_a_sixth_concern_is_one_new_class() -> None:
    """what a sixth concern costs: with decorators one new class and no edit; with flags a
    sixth switch, and twice the settings to test"""

    class CircuitBreakingPriceFeed(PriceFeedDecorator):
        """A sixth concern, written here, with nothing else changed."""

    before = len(concrete_decorators())
    supplier = SimulatedRemotePriceFeed(manual_clock())
    chain = CircuitBreakingPriceFeed(RetryingPriceFeed(supplier, 3))

    assert str(chain.quote_for(SKU).amount) == "249.00"
    assert len(concrete_decorators()) == before  # the module's own classes are unchanged
    assert 2 ** (len(flag_names()) + 1) == 2 * flags.configurations() == 64


# What the runs print


def test_every_design_prints_each_run_under_four_headings() -> None:
    """the run of every design: four headings, and each run's own lines, in the course's
    order"""
    rule = "=" * 72

    def heading(title: str) -> list[str]:
        return ["", rule, title, rule]

    assert by(every_design.every_design) == [
        *heading("THE PROBLEM"),
        *by(copy_paste.copy_paste), *by(flags.flags), *by(subclasses.subclass_chain),
        *heading("THE SOLUTION — classic decorators"),
        *by(classic.classic_chain), *by(ordering.logging_order), *by(ordering.timing_order),
        *by(ordering.cache_retry_order), *by(ordering.rate_limit_placement),
        *by(classic.vendor_feed),
        *heading("THE SOLUTION — variation: functional"),
        *by(functional.functional_chain),
        *heading("THE SOLUTION — variation: fluent assembly"),
        *by(fluent.fluent_chain),
    ]
