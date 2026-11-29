"""Naive design 3: a subclass for each concern, and one more for each combination.

The idea is one step away from the Decorator: each concern gets a class of its own. The step
it misses is the one that matters. These classes are joined by inheritance, fixed when the
code is written, and not by an attribute, chosen when the program runs. No class here holds
a price feed: `super().quote_for` is the supplier, because the supplier is the top of the
hierarchy. So `VendorPriceFeed`, which is marked `@final`, cannot take its place.

With `n` concerns whose order matters, a class for every useful combination is the sum over
`k = 1..n` of `n! / (n - k)!` classes: 4 for two concerns, 15 for three, 64 for four and 325
for five. Nobody writes 325 classes. Teams write the six or seven combinations they need
today, and each new requirement is a new class copied from an old one.
"""

from datetime import datetime, timedelta
from math import perm

from dev.kaldiroglu.decorator.middleware.console import section
from dev.kaldiroglu.decorator.middleware.domain import (
    CONCERNS,
    CallLog,
    FeedUnavailableError,
    ManualClock,
    Quote,
    SimulatedRemotePriceFeed,
    manual_clock,
)


class BasicPriceFeed(SimulatedRemotePriceFeed):
    """The base class for the order system's own price feed, to be subclassed once for each
    concern. It is the supplier itself, with a 200 ms round trip."""

    def __init__(self, clock: ManualClock) -> None:
        super().__init__(clock, timedelta(milliseconds=200))


class LoggingPriceFeed(BasicPriceFeed):
    """Logging, as a subclass."""

    def __init__(self, clock: ManualClock, log: CallLog) -> None:
        super().__init__(clock)
        self._log = log

    def quote_for(self, sku: str) -> Quote:
        self._log.record(f"asking for {sku}")
        quote = super().quote_for(sku)
        self._log.record(f"got {quote}")
        return quote


class RetryingPriceFeed(BasicPriceFeed):
    """Retrying, as a subclass."""

    def __init__(self, clock: ManualClock, max_attempts: int) -> None:
        super().__init__(clock)
        self._max_attempts = max_attempts

    def quote_for(self, sku: str) -> Quote:
        for _ in range(self._max_attempts):
            try:
                return super().quote_for(sku)
            except FeedUnavailableError as error:
                last = error
        raise last


class RetryingLoggingPriceFeed(RetryingPriceFeed):
    """Retrying and logging: the third class, and the first sign of trouble.

    It inherits the retry loop from `RetryingPriceFeed` and repeats the two log lines of
    `LoggingPriceFeed`. It also decides something for everyone: the logging is outside the
    retry loop, so three attempts give one pair of log lines, not three. If that is not what
    a caller wants, the answer is another class.
    """

    def __init__(self, clock: ManualClock, max_attempts: int, log: CallLog) -> None:
        super().__init__(clock, max_attempts)
        self._log = log

    def quote_for(self, sku: str) -> Quote:
        # The same two lines as in LoggingPriceFeed.
        self._log.record(f"asking for {sku}")
        quote = super().quote_for(sku)
        self._log.record(f"got {quote}")
        return quote


class CachingRetryingLoggingPriceFeed(RetryingLoggingPriceFeed):
    """Caching, retrying and logging, in one class whose name lists its contents.

    The name has to state both the concerns and their order, because both are fixed in the
    type. And the cache code here is the first copy of a cache that will be copied again the
    first time someone wants caching without retrying.
    """

    def __init__(self, clock: ManualClock, max_attempts: int, log: CallLog,
                 ttl: timedelta) -> None:
        super().__init__(clock, max_attempts, log)
        self._ttl = ttl
        self._cache: dict[str, Quote] = {}
        self._cached_at: dict[str, datetime] = {}

    def quote_for(self, sku: str) -> Quote:
        at = self._cached_at.get(sku)
        if at is not None and self._clock.now() - at < self._ttl:
            self._log.record(f"cache hit for {sku}")
            return self._cache[sku]

        quote = super().quote_for(sku)
        self._cache[sku] = quote
        self._cached_at[sku] = self._clock.now()
        return quote


def classes_for_every_order(concerns: int) -> int:
    """How many classes cover every non-empty set of `concerns` concerns in every order:
    the sum over `k` of `perm(concerns, k)`."""
    return sum(perm(concerns, k) for k in range(1, concerns + 1))


def subclass_chain() -> None:
    """Naive design 3: a subclass per combination."""
    section("3. a subclass per combination")
    feed = CachingRetryingLoggingPriceFeed(manual_clock(), 3, CallLog(), timedelta(seconds=60))

    feed.fail_next(1)
    feed.quote_for("SKU-200")
    feed.quote_for("SKU-200")

    print(f"  works: {feed.call_count} supplier calls (1 failure retried, then cached)")
    print("  but: the class name has to list its contents AND their order,")
    print(f"  and covering {len(CONCERNS)} concerns in every order would take "
          f"{classes_for_every_order(len(CONCERNS))} classes")
