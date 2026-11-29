"""Variation 3: the classic decorators, listed in the order a request travels.

A chain written by hand is correct, but it reads from the outside in: the outermost
decorator is written first and the supplier last and deepest. The same chain through this
builder:

    feed = (PriceFeedPipeline.around(supplier)
            .with_timing(clock, metrics)  # outermost: sees everything below it
            .with_retry(3)
            .with_cache(clock, ttl)       # innermost: closest to the supplier
            .build())

The first call is the outermost layer, so the list reads in the direction a request
travels. The builder adds no new design: it keeps the layers in a list and applies them
from the last to the first. Only the reading order changes, and the tests show that it
builds the same chain as the hand-written one.
"""

from collections.abc import Callable
from datetime import timedelta
from functools import reduce
from typing import Self

from dev.kaldiroglu.decorator.middleware.classic import (
    CachingPriceFeed,
    LoggingPriceFeed,
    RateLimitingPriceFeed,
    RetryingPriceFeed,
    TimingPriceFeed,
)
from dev.kaldiroglu.decorator.middleware.console import section
from dev.kaldiroglu.decorator.middleware.domain import (
    CallLog,
    Clock,
    Metrics,
    PriceFeed,
    PriceFeedError,
    SimulatedRemotePriceFeed,
    manual_clock,
)

type Layer = Callable[[PriceFeed], PriceFeed]


class PriceFeedPipeline:
    """A builder that collects decorators and nests them, the first added outermost."""

    def __init__(self, base: PriceFeed) -> None:
        self._base = base
        self._layers: list[Layer] = []

    @classmethod
    def around(cls, base: PriceFeed) -> Self:
        """Starts a pipeline around the feed that will sit innermost."""
        return cls(base)

    def with_logging(self, log: CallLog, name: str) -> Self:
        self._layers.append(lambda inner: LoggingPriceFeed(inner, log, name))
        return self

    def with_timing(self, clock: Clock, metrics: Metrics) -> Self:
        self._layers.append(lambda inner: TimingPriceFeed(inner, clock, metrics))
        return self

    def with_retry(self, max_attempts: int) -> Self:
        self._layers.append(lambda inner: RetryingPriceFeed(inner, max_attempts))
        return self

    def with_cache(self, clock: Clock, ttl: timedelta) -> Self:
        self._layers.append(lambda inner: CachingPriceFeed(inner, clock, ttl))
        return self

    def with_rate_limit(self, clock: Clock, limit: int, window: timedelta) -> Self:
        self._layers.append(lambda inner: RateLimitingPriceFeed(inner, clock, limit, window))
        return self

    def build(self) -> PriceFeed:
        """Applies the layers from the last to the first, so the first added is outermost."""
        return reduce(lambda feed, layer: layer(feed), reversed(self._layers), self._base)


def fluent_chain() -> None:
    """The same chain, read in the order a request travels."""
    section("the same chain, read in the order a request travels")
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)

    feed = (PriceFeedPipeline.around(supplier)
            .with_timing(clock, Metrics())
            .with_logging(CallLog(), "orders")
            .with_cache(clock, timedelta(seconds=60))
            .with_retry(3)
            .build())

    supplier.fail_next(1)
    feed.quote_for("SKU-200")
    feed.quote_for("SKU-200")

    print(f"  supplier calls : {supplier.call_count}  (identical again)")
    print("  reads top-down instead of inside-out; the behavior is unchanged")

    try:
        feed.quote_for("SKU-NOPE")
    except PriceFeedError as error:
        print(f"  unknown sku    : {error} — not retried, because it is not retryable")
