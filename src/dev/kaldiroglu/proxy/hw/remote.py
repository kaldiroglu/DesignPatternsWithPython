"""Homework 2, a remote proxy: a warehouse's stock, asked for across a network.

| GoF role    | Class                      |
|-------------|----------------------------|
| Subject     | `InventoryService`, a protocol |
| RealSubject | `WarehouseInventory`       |
| Proxy       | `RemoteInventoryProxy`     |

GoF's first kind (Proxy, Applicability, p. 208): "A remote proxy provides a local
representative for an object in a different address space."

`stock_of` says nothing about latency, failure or timeouts, and that silence is the
exercise. A loop that costs nothing against a local object costs a round trip on every
pass. The proxy did its job, it made a remote object look local, and that is how the
mistake is made.

No network is opened. `Link` stands in for it in the same process: it counts the latency
instead of sleeping, and its failures are scripted, so every run gives the same output.
"""

from collections import deque
from typing import Protocol, runtime_checkable

LATENCY_MILLIS = 120
ATTEMPTS = 3
BASKET = ("SKU-100", "SKU-200", "SKU-300", "SKU-100", "SKU-200", "SKU-300")


class RemoteCallFailedError(Exception):
    """What the network adds to `stock_of`, whether its signature says so or not."""


@runtime_checkable
class InventoryService(Protocol):
    """The Subject: how much stock is on hand. The signature does not say that the answer
    may take a long time, may fail, or may never come."""

    def stock_of(self, sku: str) -> int: ...


class WarehouseInventory:
    """The RealSubject: the warehouse's own system, as it runs in its own process."""

    def __init__(self) -> None:
        self._stock = {"SKU-100": 42, "SKU-200": 7, "SKU-300": 0}

    def stock_of(self, sku: str) -> int:
        if (on_hand := self._stock.get(sku)) is None:
            raise ValueError(f"no such item: {sku}")
        return on_hand


class Link:
    """Stands in for the network between the proxy and the warehouse. Each crossing adds
    the latency to `elapsed_millis` and may fail, as scripted by `fail_next`."""

    def __init__(self, latency_millis: int) -> None:
        self._latency_millis = latency_millis
        self._scripted_failures: deque[str] = deque()
        self.elapsed_millis = 0
        self.round_trips = 0

    def fail_next(self, times: int) -> Link:
        """The next `times` crossings fail. Returns the link, so it can be written in the
        line that creates it."""
        self._scripted_failures.extend(["the warehouse did not answer"] * times)
        return self

    def cross(self) -> None:
        """One round trip. It costs time, and may not arrive. Only the proxy calls it."""
        self.round_trips += 1
        self.elapsed_millis += self._latency_millis
        if self._scripted_failures:
            raise RemoteCallFailedError(self._scripted_failures.popleft())


class RemoteInventoryProxy:
    """The Proxy, a remote proxy: a caller cannot tell that the warehouse is on another
    machine. That is the benefit, and it is also the trap.

    The call is not the same call. It takes far longer, and it can fail for reasons that
    have nothing to do with stock. The retry is a decision, not a given: it hides a short
    outage, and makes a long one cost every attempt.
    """

    def __init__(self, warehouse: InventoryService, link: Link, attempts: int) -> None:
        self._warehouse = warehouse
        self._link = link
        self._attempts = attempts

    def stock_of(self, sku: str) -> int:
        last: RemoteCallFailedError | None = None
        for _ in range(self._attempts):
            try:
                self._link.cross()  # what stock_of does not mention
                return self._warehouse.stock_of(sku)
            except RemoteCallFailedError as failure:
                last = failure
        raise RemoteCallFailedError(f"gave up after {self._attempts} attempts: {last}")


def a_six_line_basket() -> None:
    """Homework 2: one call is one round trip, and a loop is one round trip per pass."""
    warehouse = WarehouseInventory()
    link = Link(LATENCY_MILLIS)
    inventory: InventoryService = RemoteInventoryProxy(warehouse, link, ATTEMPTS)

    print(f"stock of SKU-200: {inventory.stock_of('SKU-200')}")
    print(f"  one call: {link.round_trips} round trip, {link.elapsed_millis} ms\n")

    # Ordinary code, which would cost nothing against a local object. It gets a link of
    # its own, so the counts below are the basket's alone.
    basket_link = Link(LATENCY_MILLIS)
    basket_inventory: InventoryService = RemoteInventoryProxy(warehouse, basket_link,
                                                              ATTEMPTS)
    for sku in BASKET:
        basket_inventory.stock_of(sku)
    print(f"a six-line basket: {basket_link.round_trips} round trips, "
          f"{basket_link.elapsed_millis} ms total")
    print("""
Nothing in InventoryService warned that a loop costs a round trip
per iteration. The proxy did its job perfectly — it made a remote
object look local — and that is precisely how the mistake is made.

The exercise: what would you add to the interface, or to the proxy,
so the caller finds out before production does?""")

    print("\n-- and when the link is down --")
    flaky = Link(LATENCY_MILLIS).fail_next(2)
    retrying = RemoteInventoryProxy(warehouse, flaky, ATTEMPTS)
    print(f"stock after two failures: {retrying.stock_of('SKU-100')}")
    print(f"  {flaky.round_trips} round trips to answer one question")
