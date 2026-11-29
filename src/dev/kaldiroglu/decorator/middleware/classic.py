"""The Decorator, written the classic way: one class for each concern, and a base class that
holds the next price feed and forwards to it.

| GoF role          | Class                                                      |
|-------------------|------------------------------------------------------------|
| Component         | `PriceFeed`, a protocol                                    |
| ConcreteComponent | `SimulatedRemotePriceFeed`, `VendorPriceFeed`              |
| Decorator         | `PriceFeedDecorator`                                       |
| ConcreteDecorator | `LoggingPriceFeed`, `TimingPriceFeed`, `RetryingPriceFeed`, |
|                   | `CachingPriceFeed`, `RateLimitingPriceFeed`                |

Six classes cover all five concerns in every order. A decorator does not have to forward
exactly once: logging and timing forward once, retrying one or more times, and the cache
not at all on a hit.
"""

from datetime import datetime, timedelta
from typing import NamedTuple

from dev.kaldiroglu.decorator.middleware.console import section
from dev.kaldiroglu.decorator.middleware.domain import (
    CallLog,
    Clock,
    Metrics,
    PriceFeed,
    PriceFeedError,
    Quote,
    RateLimitExceededError,
    SimulatedRemotePriceFeed,
    VendorPriceFeed,
    manual_clock,
    milliseconds,
)

TTL = timedelta(seconds=60)


class PriceFeedDecorator:
    """The Decorator: it has the `PriceFeed` method, and it holds a `PriceFeed`, the next
    one in the chain. By default it only forwards.

    Compare it with `subclasses.BasicPriceFeed`, which holds no feed: it is the supplier's
    subclass. An attribute in place of a base class is the difference between a hierarchy
    that must foresee every combination and a chain that is built when the program runs.

    GoF implementation issue 2 (omitting the abstract Decorator class), p. 179, says this
    class is not needed when there is only one responsibility to add. There are five here,
    so it holds the forwarding that all five share.
    """

    def __init__(self, inner: PriceFeed) -> None:
        self._inner = inner

    @property
    def inner(self) -> PriceFeed:
        """The next feed in the chain. Every decorator calls it, or decides not to."""
        return self._inner

    def quote_for(self, sku: str) -> Quote:
        return self._inner.quote_for(sku)


class LoggingPriceFeed(PriceFeedDecorator):
    """Writes a line before the call and a line after it.

    Where it sits in the chain decides what it sees. Outside the retry decorator it logs one
    pair of lines for each request; inside it, one pair for each attempt. Neither is more
    correct, and the person who builds the chain now makes the choice.
    """

    def __init__(self, inner: PriceFeed, log: CallLog, name: str = "feed") -> None:
        super().__init__(inner)
        self._log = log
        self._name = name  # in every line, so a chain with two loggers stays readable

    def quote_for(self, sku: str) -> Quote:
        self._log.record(f"{self._name}: asking for {sku}")
        try:
            quote = self.inner.quote_for(sku)
        except PriceFeedError as error:
            self._log.record(f"{self._name}: failed for {sku} — {error}")
            raise  # a decorator records the failure; it does not hide it
        self._log.record(f"{self._name}: got {quote}")
        return quote


class TimingPriceFeed(PriceFeedDecorator):
    """Records how long the call took, failures included.

    It measures everything inside it. Outermost, it reports what the caller waited for,
    cache hits and retries included; innermost, the supplier's own latency. One class gives
    two useful numbers, and the chain decides which one.
    """

    def __init__(self, inner: PriceFeed, clock: Clock, metrics: Metrics) -> None:
        super().__init__(inner)
        self._clock = clock
        self._metrics = metrics

    def quote_for(self, sku: str) -> Quote:
        started_at = self._clock.now()
        try:
            return self.inner.quote_for(sku)
        finally:
            self._metrics.record(sku, self._clock.now() - started_at)


class RetryingPriceFeed(PriceFeedDecorator):
    """Calls the next feed again when the failure is worth trying again.

    This decorator may call the next feed more than once. A decorator is not bound to
    forward exactly one request: the cache forwards none on a hit, logging and timing one,
    and this class several.
    """

    def __init__(self, inner: PriceFeed, max_attempts: int) -> None:
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        super().__init__(inner)
        self._max_attempts = max_attempts

    def quote_for(self, sku: str) -> Quote:
        for _ in range(self._max_attempts):
            try:
                return self.inner.quote_for(sku)
            except PriceFeedError as error:
                if not error.retryable:
                    raise  # an unknown item is still unknown on the third try
                last = error
        raise last


class _Entry(NamedTuple):
    quote: Quote
    stored_at: datetime


class CachingPriceFeed(PriceFeedDecorator):
    """Answers from memory while an entry is still fresh.

    On a hit it does not forward at all, and that is why its place in the chain matters
    more than any other's: everything inside it is skipped, the supplier and also any
    retrying, rate limiting or timing that sits further in. A failure is not stored, so the
    next caller gets a fresh attempt.
    """

    def __init__(self, inner: PriceFeed, clock: Clock, ttl: timedelta) -> None:
        super().__init__(inner)
        self._clock = clock
        self._ttl = ttl
        self._entries: dict[str, _Entry] = {}
        self.hits = 0
        self.misses = 0

    def quote_for(self, sku: str) -> Quote:
        entry = self._entries.get(sku)
        if entry is not None and self._clock.now() - entry.stored_at < self._ttl:
            self.hits += 1
            return entry.quote
        self.misses += 1
        quote = self.inner.quote_for(sku)
        self._entries[sku] = _Entry(quote, self._clock.now())
        return quote


class RateLimitingPriceFeed(PriceFeedDecorator):
    """Refuses to make more than `limit` calls in each window of time.

    Contracts with suppliers say "1000 calls an hour", and going over the quota costs money.
    The question is not how to count but what to count, and the place of this decorator
    relative to the cache decides it.
    """

    def __init__(self, inner: PriceFeed, clock: Clock, limit: int, window: timedelta) -> None:
        super().__init__(inner)
        self._clock = clock
        self._limit = limit
        self._window = window
        self._window_started_at = clock.now()
        self._calls_in_window = 0

    def quote_for(self, sku: str) -> Quote:
        if self._clock.now() - self._window_started_at >= self._window:
            self._window_started_at = self._clock.now()
            self._calls_in_window = 0
        if self._calls_in_window >= self._limit:
            raise RateLimitExceededError(self._limit)
        self._calls_in_window += 1
        return self.inner.quote_for(sku)

    @property
    def calls_in_window(self) -> int:
        return self._calls_in_window


def concrete_decorators() -> list[type[PriceFeedDecorator]]:
    """The ConcreteDecorators of this module: its classes that inherit from
    `PriceFeedDecorator`."""
    return [cls for cls in PriceFeedDecorator.__subclasses__() if cls.__module__ == __name__]


def classic_chain() -> None:
    """The same behavior as the three naive designs, from five decorators."""
    section("the same behavior, assembled from five independent decorators")
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    log = CallLog()
    metrics = Metrics()

    feed = TimingPriceFeed(
        LoggingPriceFeed(
            CachingPriceFeed(
                RetryingPriceFeed(supplier, 3),
                clock, TTL),
            log, "orders"),
        clock, metrics)

    supplier.fail_next(1)
    feed.quote_for("SKU-200")
    feed.quote_for("SKU-200")

    print(f"  supplier calls : {supplier.call_count}  (1 retried failure, then a cache hit)")
    print(f"  log lines      : {len(log)}")
    print(f"  timed calls    : {len(metrics)}, slowest {milliseconds(metrics.slowest)} ms")
    print(f"  classes needed : {len(concrete_decorators())} decorators + 1 base, "
          "for every combination and order")


def vendor_feed() -> None:
    """Decorating a class marked final, where subclassing cannot go."""
    section("decorating a class you are not allowed to subclass")
    vendor = VendorPriceFeed()  # @final: a type checker refuses a subclass of it
    log = CallLog()

    decorated = CachingPriceFeed(LoggingPriceFeed(vendor, log, "vendor"), manual_clock(), TTL)
    decorated.quote_for("SKU-999")
    decorated.quote_for("SKU-999")

    print(f"  vendor calls: {vendor.call_count} for 2 requests, "
          "with logging and caching added")
    print(f"  log lines   : {len(log)} (logging is inside the cache, so it saw one call)")
    print("  subclassing was never an option here — decoration did not need one")
