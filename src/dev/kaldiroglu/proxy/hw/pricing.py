"""Homework 1, a caching proxy: a price service that charges for every call.

| GoF role    | Class                  |
|-------------|------------------------|
| Subject     | `PriceService`, a protocol |
| RealSubject | `SupplierPriceService` |
| Proxy       | `CachingPriceProxy`    |

GoF do not name this kind of proxy. It answers a repeated question within the time to
live without calling the supplier at all. That is what separates it from a decorator: a
decorator forwards and adds to the answer; this proxy forwards only sometimes, and the
saving is in the times it does not.

The saving is the easy half. The hard half is invalidation: for up to one time to live,
the proxy returns a price that the supplier has already changed. No pattern fixes that;
somebody has to decide how old a price the business can accept.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Protocol, runtime_checkable

CENTS = Decimal("0.01")
TTL_MILLIS = 60_000


@dataclass(frozen=True)
class Money:
    """A price, held to two places and rounded half up. It prints as `249.00`."""

    amount: Decimal

    @classmethod
    def of(cls, amount: str) -> Money:
        return cls(Decimal(amount).quantize(CENTS, rounding=ROUND_HALF_UP))

    def __str__(self) -> str:
        return f"{self.amount:f}"


@runtime_checkable
class PriceService(Protocol):
    """The Subject: somewhere a price can be had from."""

    def price_of(self, sku: str) -> Money: ...


class Clock(Protocol):
    """Where the proxy gets the time from, in milliseconds. It is passed in, so the tests
    check the expiry without sleeping."""

    def millis(self) -> int: ...


class ManualClock:
    """A clock that moves only when it is told to."""

    def __init__(self) -> None:
        self._now = 0

    def millis(self) -> int:
        return self._now

    def advance(self, millis: int) -> None:
        self._now += millis


class SupplierPriceService:
    """The RealSubject: the supplier's service, which charges for every call. It counts its
    calls, because the whole case for a proxy in front of it is that the count goes down."""

    CATALOG = {"SKU-100": "19.90", "SKU-200": "249.00", "SKU-300": "7.45"}

    def __init__(self) -> None:
        self.calls = 0

    def price_of(self, sku: str) -> Money:
        self.calls += 1
        if (amount := self.CATALOG.get(sku)) is None:
            raise ValueError(f"no such item: {sku}")
        return Money.of(amount)


@dataclass(frozen=True)
class _Entry:
    price: Money
    stored_at: int


class CachingPriceProxy:
    """The Proxy: answers a repeated question from its cache while the entry is younger
    than the time to live, and asks the supplier otherwise."""

    def __init__(self, supplier: PriceService, clock: Clock, ttl_millis: int) -> None:
        self._supplier = supplier
        self._clock = clock
        self._ttl_millis = ttl_millis
        self._cache: dict[str, _Entry] = {}
        self.hits = 0
        self.misses = 0

    def price_of(self, sku: str) -> Money:
        entry = self._cache.get(sku)
        if entry is not None and self._clock.millis() - entry.stored_at < self._ttl_millis:
            self.hits += 1
            return entry.price
        self.misses += 1
        price = self._supplier.price_of(sku)  # the only line that costs money
        self._cache[sku] = _Entry(price, self._clock.millis())
        return price

    def invalidate(self, sku: str) -> None:
        """Throws the entry away: the manual half of invalidation."""
        self._cache.pop(sku, None)


def five_requests() -> None:
    """Homework 1: five requests cost one supplier call, until the time to live expires."""
    supplier = SupplierPriceService()
    clock = ManualClock()
    proxy = CachingPriceProxy(supplier, clock, TTL_MILLIS)

    for _ in range(5):
        proxy.price_of("SKU-200")
    print(f"five requests -> {supplier.calls} supplier call(s), {proxy.hits} hit(s)")

    clock.advance(TTL_MILLIS + 1_000)
    proxy.price_of("SKU-200")
    print(f"after the TTL expires -> {supplier.calls} supplier call(s)")

    print("""
The saving is real and it is the easy half.

The hard half is that between the supplier changing a price and
the TTL expiring, this proxy returns a number that is wrong — and
confidently. No pattern fixes that; somebody has to decide how
stale the business can afford to be.""")
