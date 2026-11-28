"""Stage three: each status is an enum member with its own rules.

This is the best of the three designs. The rules of one status are in one place: read
`ShippedRules` to see what a shipped order may do. Each rule returns the next status, so
the transitions are in the statuses. A new status is one new member and its rules.

The limit: an enum member is one object, shared by every order. So are its rules. Neither
can hold one order's data. A shipped order has a tracking number and a count of failed
delivery attempts, and both have to live in `EnumOrder`: attributes that mean something
only while the order is shipped, and that every transition must remember to set or reset.
`PaidRules.ship` does not reset the count. A reset there would fix this bug, but it is a
rule someone must remember, and nothing clears the tracking number when a shipment ends.

The promise of the story: a courier gets three delivery attempts. After three failures the
parcel goes back to the warehouse and can be shipped again, with three new attempts. Here
the second shipment starts at three, because nothing reset the count. Its first failure is
attempt 4, which is never equal to 3, so the parcel never goes back again: the courier has
no limit.
"""

from enum import Enum

from dev.kaldiroglu.state.order.common import RequestRefusedError, listed

MAX_ATTEMPTS = 3
"""Failed delivery attempts before the parcel goes back to the warehouse."""


class EnumOrder:
    """Stage three's order. It passes every request to its `OrderStatus` member, and it also
    holds the data that belongs to one status only.
    """

    def __init__(self) -> None:
        self._status = OrderStatus.PLACED
        self.tracking_number = ""      # means something only while the order is shipped
        self.failed_attempts = 0       # means something only while the order is shipped
        self._events: list[str] = []

    @property
    def status(self) -> OrderStatus:
        return self._status

    @property
    def events(self) -> tuple[str, ...]:
        """What happened to the order, oldest first."""
        return tuple(self._events)

    def pay(self) -> None:
        self._status = self._status.pay(self)

    def ship(self, tracking_number: str) -> None:
        self._status = self._status.ship(self, tracking_number)

    def fail_delivery(self) -> None:
        self._status = self._status.fail_delivery(self)

    def deliver(self) -> None:
        self._status = self._status.deliver(self)

    def cancel(self) -> None:
        self._status = self._status.cancel(self)

    def _record(self, event: str) -> None:
        """Adds an event. The rules call it; clients do not."""
        self._events.append(event)


class StatusRules:
    """What one status allows. By default every request is refused; the rules of a status
    override only the requests that status allows.
    """

    def pay(self, order: EnumOrder) -> OrderStatus:
        raise _refused("pay", order)

    def ship(self, order: EnumOrder, tracking_number: str) -> OrderStatus:
        raise _refused("ship", order)

    def fail_delivery(self, order: EnumOrder) -> OrderStatus:
        raise _refused("record a failed delivery for", order)

    def deliver(self, order: EnumOrder) -> OrderStatus:
        raise _refused("deliver", order)

    def cancel(self, order: EnumOrder) -> OrderStatus:
        raise _refused("cancel", order)


class PlacedRules(StatusRules):
    """A placed order may be paid or cancelled."""

    def pay(self, order: EnumOrder) -> OrderStatus:
        order._record("paid")
        return OrderStatus.PAID

    def cancel(self, order: EnumOrder) -> OrderStatus:
        order._record("cancelled")
        return OrderStatus.CANCELLED


class PaidRules(StatusRules):
    """A paid order may be shipped or cancelled."""

    def ship(self, order: EnumOrder, tracking_number: str) -> OrderStatus:
        order.tracking_number = tracking_number    # the attempt count is not reset
        order._record(f"shipped {tracking_number}")
        return OrderStatus.SHIPPED

    def cancel(self, order: EnumOrder) -> OrderStatus:
        order._record("cancelled, refund issued")
        return OrderStatus.CANCELLED


class ShippedRules(StatusRules):
    """A shipped order may fail a delivery or be delivered. Its count is in the order."""

    def fail_delivery(self, order: EnumOrder) -> OrderStatus:
        order.failed_attempts += 1
        order._record(f"delivery attempt {order.failed_attempts} failed")
        if order.failed_attempts == MAX_ATTEMPTS:
            order._record("back to the warehouse")
            return OrderStatus.PAID
        return OrderStatus.SHIPPED

    def deliver(self, order: EnumOrder) -> OrderStatus:
        order._record("delivered")
        return OrderStatus.DELIVERED


class OrderStatus(Enum):
    """Stage three's statuses. The value of each member is its rules, and each request is
    passed to them. Delivered and cancelled allow nothing, so they keep the defaults.
    """

    PLACED = PlacedRules()
    PAID = PaidRules()
    SHIPPED = ShippedRules()
    DELIVERED = StatusRules()
    CANCELLED = StatusRules()

    def pay(self, order: EnumOrder) -> OrderStatus:
        return self.value.pay(order)

    def ship(self, order: EnumOrder, tracking_number: str) -> OrderStatus:
        return self.value.ship(order, tracking_number)

    def fail_delivery(self, order: EnumOrder) -> OrderStatus:
        return self.value.fail_delivery(order)

    def deliver(self, order: EnumOrder) -> OrderStatus:
        return self.value.deliver(order)

    def cancel(self, order: EnumOrder) -> OrderStatus:
        return self.value.cancel(order)


def _refused(action: str, order: EnumOrder) -> RequestRefusedError:
    return RequestRefusedError(f"cannot {action} a {order.status.name.lower()} order")


def back_from_the_first_shipment() -> EnumOrder:
    """The first shipment of stage three: paid, shipped as TR-1, and three failed delivery
    attempts, so the parcel is back at the warehouse.
    """
    order = EnumOrder()
    order.pay()
    order.ship("TR-1")
    for _ in range(3):
        order.fail_delivery()
    return order


def stage_three() -> None:
    """Stage three: three failures send the parcel back; the second shipment fails as 4 to 8."""
    order = back_from_the_first_shipment()
    print(f"Stage three, first shipment:  {listed(order.events)} -> {order.status.name}")

    start = len(order.events)
    order.ship("TR-2")
    for _ in range(5):
        order.fail_delivery()
    print(f"Stage three, second shipment: {listed(order.events[start:])} -> {order.status.name}")
    print("The count was not reset, so it never equals 3 again: the courier has no limit.")


def second_shipment() -> None:
    """The problem with stage three: the second shipment's failures are attempts 4 to 8."""
    order = back_from_the_first_shipment()
    order.ship("TR-2")
    for _ in range(5):
        order.fail_delivery()
    events = order.events
    print(f"Stage three, second shipment: {listed(events[events.index('shipped TR-2'):])}"
          f" -> {order.status.name}")
    print("The count was not reset, so it never equals 3 again: the courier has no limit.")
