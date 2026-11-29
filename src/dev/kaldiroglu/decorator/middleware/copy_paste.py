"""Naive design 1: the cross-cutting code written at each call site, once per call site.

This is how the problem starts in real code. Someone adds a retry loop where a failure
happened, someone else adds a cache where the slowness hurt, and each change makes sense
where it is made. Read the two methods of `CopyPasteOrderService` and look for the
differences. They were the same code once.
"""

from datetime import datetime, timedelta

from dev.kaldiroglu.decorator.middleware.console import section
from dev.kaldiroglu.decorator.middleware.domain import (
    CallLog,
    Clock,
    FeedUnavailableError,
    PriceFeed,
    Quote,
    SimulatedRemotePriceFeed,
    manual_clock,
)

CACHE_TTL = timedelta(seconds=60)


class CopyPasteOrderService:
    """Two call sites, each with its own copy of logging, retrying and caching."""

    def __init__(self, feed: PriceFeed, clock: Clock, log: CallLog) -> None:
        self._feed = feed
        self._clock = clock
        self._log = log
        self._cache: dict[str, Quote] = {}
        self._cached_at: dict[str, datetime] = {}

    def price_for_order(self, sku: str) -> Quote:
        """Prices an item for a new order."""
        cached_time = self._cached_at.get(sku)
        if cached_time is not None and self._clock.now() - cached_time < CACHE_TTL:
            self._log.record(f"order: cache hit for {sku}")
            return self._cache[sku]

        for attempt in range(1, 4):
            try:
                self._log.record(f"order: calling supplier for {sku}, attempt {attempt}")
                quote = self._feed.quote_for(sku)
                self._cache[sku] = quote
                self._cached_at[sku] = self._clock.now()
                return quote
            except FeedUnavailableError as error:
                last = error
                self._log.record(f"order: attempt {attempt} failed for {sku}")
        raise last

    def price_for_reorder(self, sku: str) -> Quote:
        """Prices an item for a reorder. Written three months later by copying the method
        above.

        Four things drifted, and each one is a real bug:

        1. the retry count is 2 here and 3 above; nobody decided that, it just happened;
        2. failures are not logged, so a reorder that retries looks healthy;
        3. the quote is put in the cache but its time is not stored, so an entry written
           here can never be read back: the lookup needs the time. The reorder path pays
           the supplier for every call, and in a review it seems to have a cache;
        4. the expiry check reads `<=` and not `<`, an off-by-one nobody will find.

        The design does nothing to stop any of this: the concerns have no place of their
        own, so they live wherever they were typed, and there is no single place to fix them.
        """
        cached_time = self._cached_at.get(sku)
        if cached_time is not None and self._clock.now() - cached_time <= CACHE_TTL:
            self._log.record(f"reorder: cache hit for {sku}")
            return self._cache[sku]

        for attempt in range(1, 3):
            try:
                self._log.record(f"reorder: calling supplier for {sku}, attempt {attempt}")
                quote = self._feed.quote_for(sku)
                self._cache[sku] = quote
                return quote
            except FeedUnavailableError as error:
                last = error
        raise last


def copy_paste() -> None:
    """Naive design 1: the cross-cutting code copied to each call site."""
    section("1. cross-cutting code copied to each call site")
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    log = CallLog()
    service = CopyPasteOrderService(supplier, clock, log)

    supplier.fail_next(1)
    service.price_for_order("SKU-200")
    after_order = len(log)

    supplier.fail_next(1)
    service.price_for_reorder("SKU-100")

    print(f"  price_for_order logged   {after_order} lines (retry included)")
    print(f"  price_for_reorder logged {len(log) - after_order} lines — the failure was never "
          "logged, because that line was not copied")
    print("  the two methods now differ in retry count, logging, and whether")
    print("  their cache works at all — the reorder copy never writes a timestamp")
