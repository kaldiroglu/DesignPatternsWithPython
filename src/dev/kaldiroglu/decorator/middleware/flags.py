"""Naive design 2: one class that does everything, switched on and off by flags.

This is the usual answer to design 1: "the copies are the problem, so let us put the code in
one place". It is a real step forward, because the logic now exists once. It fixes nothing
else:

- Five flags give 2 ** 5 = 32 configurations, and the tests cover a few of them. The rest
  are paths that ship untested.
- Every new concern edits this class. A circuit breaker means changing a class that
  caching, retrying and rate limiting all depend on, and testing all 32 configurations
  again (the open-closed principle broken).
- The order is fixed in `quote_for`: the cache is checked before the rate limiter, and the
  retry loop runs inside both. A caller that needs another order cannot have it without
  editing this method for everyone.
- The concerns depend on each other. With the cache on, the timing measures cache hits too;
  one flag changes what another concern reports, and no concern can be tested alone.
"""

import inspect
from datetime import datetime, timedelta
from typing import Self

from dev.kaldiroglu.decorator.middleware.console import section
from dev.kaldiroglu.decorator.middleware.domain import (
    CallLog,
    Clock,
    FeedUnavailableError,
    Metrics,
    PriceFeed,
    Quote,
    RateLimitExceededError,
    SimulatedRemotePriceFeed,
    manual_clock,
)


class FlaggedPriceFeed:
    """One price feed with five switches, the settings each switch needs, and the state
    each switch keeps."""

    def __init__(self, supplier: PriceFeed, clock: Clock, *,
                 logging_enabled: bool, timing_enabled: bool, retry_enabled: bool,
                 caching_enabled: bool, rate_limit_enabled: bool,
                 log: CallLog, metrics: Metrics, max_attempts: int,
                 cache_ttl: timedelta, rate_limit: int, rate_limit_window: timedelta) -> None:
        self._supplier = supplier
        self._clock = clock
        self._logging_enabled = logging_enabled
        self._timing_enabled = timing_enabled
        self._retry_enabled = retry_enabled
        self._caching_enabled = caching_enabled
        self._rate_limit_enabled = rate_limit_enabled
        self._log = log
        self._metrics = metrics
        self._max_attempts = max_attempts
        self._cache_ttl = cache_ttl
        self._rate_limit = rate_limit
        self._rate_limit_window = rate_limit_window
        self._cache: dict[str, Quote] = {}
        self._cached_at: dict[str, datetime] = {}
        self._window_started_at = clock.now()
        self._calls_in_window = 0

    @classmethod
    def fully_enabled(cls, supplier: PriceFeed, clock: Clock, log: CallLog,
                      metrics: Metrics) -> Self:
        """Every switch on, with the settings the order system uses."""
        return cls(supplier, clock,
                   logging_enabled=True, timing_enabled=True, retry_enabled=True,
                   caching_enabled=True, rate_limit_enabled=True,
                   log=log, metrics=metrics, max_attempts=3,
                   cache_ttl=timedelta(seconds=60), rate_limit=10,
                   rate_limit_window=timedelta(seconds=1))

    def quote_for(self, sku: str) -> Quote:
        started_at = self._clock.now()

        if self._logging_enabled:
            self._log.record(f"asked for {sku}")

        if self._caching_enabled:
            at = self._cached_at.get(sku)
            if at is not None and self._clock.now() - at < self._cache_ttl:
                if self._logging_enabled:
                    self._log.record(f"cache hit for {sku}")
                if self._timing_enabled:
                    self._metrics.record(sku, self._clock.now() - started_at)
                return self._cache[sku]

        if self._rate_limit_enabled:
            if self._clock.now() - self._window_started_at >= self._rate_limit_window:
                self._window_started_at = self._clock.now()
                self._calls_in_window = 0
            if self._calls_in_window >= self._rate_limit:
                raise RateLimitExceededError(self._rate_limit)
            self._calls_in_window += 1

        attempts = self._max_attempts if self._retry_enabled else 1
        for attempt in range(1, attempts + 1):
            try:
                quote = self._supplier.quote_for(sku)
                if self._caching_enabled:
                    self._cache[sku] = quote
                    self._cached_at[sku] = self._clock.now()
                if self._timing_enabled:
                    self._metrics.record(sku, self._clock.now() - started_at)
                if self._logging_enabled:
                    self._log.record(f"got {quote}")
                return quote
            except FeedUnavailableError as error:
                last = error
                if self._logging_enabled:
                    self._log.record(f"attempt {attempt} failed for {sku}")

        if self._timing_enabled:
            self._metrics.record(sku, self._clock.now() - started_at)
        raise last


def flag_names() -> tuple[str, ...]:
    """The switches of `FlaggedPriceFeed`: its parameters that take a `bool`."""
    parameters = inspect.signature(FlaggedPriceFeed).parameters.values()
    return tuple(parameter.name for parameter in parameters if parameter.annotation is bool)


def configurations() -> int:
    """How many ways the switches can be set: each one is on or off."""
    return 1 << len(flag_names())  # 2 to the power of the number of switches


def flags() -> None:
    """Naive design 2: one class, five boolean flags."""
    section("2. one class, five boolean flags")
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    feed = FlaggedPriceFeed.fully_enabled(supplier, clock, CallLog(), Metrics())

    feed.quote_for("SKU-200")
    feed.quote_for("SKU-200")
    print(f"  works: {supplier.call_count} supplier call for 2 requests")
    print(f"  but: {len(flag_names())} booleans = {configurations()} configurations, "
          "and the cache/retry order")
    print("  is welded into one method that every concern has to share")


def flags_rate_limit() -> None:
    """The fixed order of the flags: the limiter counts requests, not supplier calls."""
    section("a limit of three, with three attempts per request")
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    feed = FlaggedPriceFeed(supplier, clock,
                            logging_enabled=False, timing_enabled=False, retry_enabled=True,
                            caching_enabled=False, rate_limit_enabled=True,
                            log=CallLog(), metrics=Metrics(), max_attempts=3,
                            cache_ttl=timedelta(seconds=60), rate_limit=3,
                            rate_limit_window=timedelta(minutes=1))

    counted = 0
    for _ in range(3):
        supplier.fail_next(2)  # each request meets two outages
        feed.quote_for("SKU-200")
        counted += 1
    try:
        feed.quote_for("SKU-200")
    except RateLimitExceededError:
        print("  fourth request  : refused")

    print(f"  limiter counted : {counted}")
    print(f"  supplier calls  : {supplier.call_count}")
