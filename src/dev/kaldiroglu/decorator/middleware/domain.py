"""What the order system and its supplier share, in every design of this example.

The supplier's price feed has one method, `quote_for(sku)`. Every design in this example,
with the pattern or without it, adds logging, timing, retrying, caching and rate limiting
around that one call.

The measuring instruments live here too. `SimulatedRemotePriceFeed` counts its calls, and
its failures are scripted with `fail_next`, so nothing is random. `ManualClock` moves only
when told, so latency, cache expiry and rate-limit windows are exact and no test sleeps.
`CallLog` and `Metrics` keep what they record, so a test can read what was logged and in
what order.
"""

from collections import deque
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import ClassVar, Protocol, Self, final, runtime_checkable


CONCERNS = ("logging", "timing", "retrying", "caching", "rate limiting")
"""The five requirements that arrive around the one call, in every design."""


@dataclass(frozen=True)
class Quote:
    """A supplier's price for one item. It prints as `SKU-200 = 249.00 EUR`."""

    sku: str
    amount: Decimal
    currency: str = "EUR"

    @classmethod
    def of(cls, sku: str, amount: str) -> Quote:
        """A quote in euros, from the amount as text: `Quote.of("SKU-200", "249.00")`."""
        return cls(sku, Decimal(amount))

    def __str__(self) -> str:
        return f"{self.sku} = {self.amount} {self.currency}"


@runtime_checkable
class PriceFeed(Protocol):
    """The Component: what the order system needs from a supplier, the price of one item.

    The whole example depends on how small this is: one method, one argument, one result.
    `quote_for` raises `FeedUnavailableError` when the supplier could not be reached, which
    is worth trying again, and `UnknownSkuError` when the supplier does not sell the item,
    which is not.
    """

    def quote_for(self, sku: str) -> Quote: ...


class PriceFeedError(Exception):
    """Anything that can go wrong when the order system asks the supplier for a price.

    `retryable` says whether the same call could succeed if it is tried again. The retry
    decorator reads it instead of catching every error: trying again a call that can never
    succeed only adds load to a supplier that is already saying no.
    """

    retryable: ClassVar[bool]


class FeedUnavailableError(PriceFeedError):
    """The supplier could not be reached. Trying again may work."""

    retryable = True


class UnknownSkuError(PriceFeedError):
    """The supplier does not sell this item. Asking again does not change that."""

    retryable = False

    def __init__(self, sku: str) -> None:
        super().__init__(f"unknown sku: {sku}")


class RateLimitExceededError(PriceFeedError):
    """The order system's own quota for this supplier is used up for now.

    It is not retryable: trying again at once only spends more of the quota. Whether to wait
    and try later is for the caller to decide, not for a retry loop that does not know the
    time.
    """

    retryable = False

    def __init__(self, limit: int) -> None:
        super().__init__(f"rate limit of {limit} calls per window exceeded")


class Clock(Protocol):
    """Where the code gets "now" from.

    Timing, cache expiry and rate limiting all depend on time. A clock that is passed in
    lets their tests state exact facts, such as "after 61 seconds the entry is gone",
    without sleeping.
    """

    def now(self) -> datetime: ...


class ManualClock:
    """A clock that stands still until `advance` is called."""

    def __init__(self, start: datetime) -> None:
        self._now = start

    def now(self) -> datetime:
        return self._now

    def advance(self, amount: timedelta) -> None:
        self._now += amount


def manual_clock() -> ManualClock:
    """A clock that moves only when a test or a run tells it to, from 2026-07-27 09:00 UTC."""
    return ManualClock(datetime(2026, 7, 27, 9, 0, tzinfo=UTC))


class CallLog:
    """Where log lines go. It keeps them in a list, so a test can read what was logged and
    in what order; that is how the order of the decorators becomes visible."""

    def __init__(self) -> None:
        self._lines: list[str] = []

    def record(self, line: str) -> None:
        self._lines.append(line)

    @property
    def lines(self) -> tuple[str, ...]:
        return tuple(self._lines)

    def __len__(self) -> int:
        return len(self._lines)

    def clear(self) -> None:
        self._lines.clear()


@dataclass(frozen=True)
class Sample:
    """One measured call: the item asked for, and how long the call took."""

    sku: str
    elapsed: timedelta


class Metrics:
    """Where timings go."""

    def __init__(self) -> None:
        self._samples: list[Sample] = []

    def record(self, sku: str, elapsed: timedelta) -> None:
        self._samples.append(Sample(sku, elapsed))

    @property
    def samples(self) -> tuple[Sample, ...]:
        return tuple(self._samples)

    def __len__(self) -> int:
        return len(self._samples)

    @property
    def slowest(self) -> timedelta:
        """The longest sample, or no time at all when nothing was measured."""
        return max((sample.elapsed for sample in self._samples), default=timedelta())


def milliseconds(amount: timedelta) -> int:
    """`amount` in whole milliseconds, as the runs print it."""
    return amount // timedelta(milliseconds=1)


class SimulatedRemotePriceFeed:
    """A ConcreteComponent: it stands in for the supplier's remote service.

    It is the measuring instrument of the whole example. It counts the calls it receives, so
    a design that caches can be shown to make fewer calls, and a design that retries more.
    Each call moves the clock on by the latency, 200 ms unless told otherwise. Failures are
    scripted: `fail_next(n)` makes the next `n` calls fail. Nothing is random, so every test
    and every run prints the same thing each time.
    """

    def __init__(self, clock: ManualClock,
                 latency: timedelta = timedelta(milliseconds=200)) -> None:
        self._clock = clock
        self._latency = latency
        self._catalog = {"SKU-100": "19.90", "SKU-200": "249.00", "SKU-300": "7.45"}
        self._scripted_failures: deque[PriceFeedError] = deque()
        self._call_count = 0

    def fail_next(self, count: int) -> Self:
        """Makes each of the next `count` calls fail as an outage."""
        self._scripted_failures.extend(
            FeedUnavailableError("supplier did not answer") for _ in range(count))
        return self

    def quote_for(self, sku: str) -> Quote:
        self._call_count += 1
        self._clock.advance(self._latency)  # a remote call costs time, and the clock says so
        if self._scripted_failures:
            raise self._scripted_failures.popleft()
        if sku not in self._catalog:
            raise UnknownSkuError(sku)
        return Quote.of(sku, self._catalog[sku])

    @property
    def call_count(self) -> int:
        """How many times the supplier was called."""
        return self._call_count

    def reset_call_count(self) -> None:
        self._call_count = 0


@final
class VendorPriceFeed:
    """A ConcreteComponent that arrives in a vendor's package, marked `@final`.

    A type checker refuses a subclass of it, so adding behavior by subclassing is not open
    here. A decorator needs nothing from the object it wraps except the `PriceFeed` method,
    so every decorator in this example works with this feed unchanged. Python itself does
    not stop a subclass when the program runs; the marker is a promise that the type
    checker keeps.
    """

    def __init__(self) -> None:
        self._call_count = 0

    def quote_for(self, sku: str) -> Quote:
        self._call_count += 1
        return Quote.of(sku, "42.00")  # the vendor's flat rate

    @property
    def call_count(self) -> int:
        return self._call_count
