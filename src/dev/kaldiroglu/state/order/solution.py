"""The pattern: an order that passes each request to its state, and five states.

`Order` is the Context, `OrderState` the State, and `Placed`, `Paid`, `Shipped`,
`Delivered` and `Cancelled` the ConcreteStates. Each state is a frozen dataclass, and each
request returns the next state. `Shipped` holds the tracking number and the failed attempts
of its own shipment, so a new shipment is a new `Shipped` whose count starts at zero.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import ClassVar

from dev.kaldiroglu.state.order.common import RequestRefusedError, listed
from dev.kaldiroglu.state.order.enum_states import EnumOrder


class Order:
    """The Context: an order that passes every request to its current state.

    Compare the three orders without the pattern. This one has no flags, no `match` and no
    attribute that belongs to one status. Each method is one line: ask the state, and keep
    the state it answers with. To the caller, the order seems to change its class as its
    status changes, which is how GoF's intent puts it.
    """

    def __init__(self) -> None:
        self._state: OrderState = Placed()
        self._events: list[str] = []

    @property
    def state(self) -> OrderState:
        return self._state

    @property
    def events(self) -> tuple[str, ...]:
        """What happened to the order, oldest first."""
        return tuple(self._events)

    def pay(self) -> None:
        self._state = self._state.pay(self)

    def ship(self, tracking_number: str) -> None:
        self._state = self._state.ship(self, tracking_number)

    def fail_delivery(self) -> None:
        self._state = self._state.fail_delivery(self)

    def deliver(self) -> None:
        self._state = self._state.deliver(self)

    def cancel(self) -> None:
        self._state = self._state.cancel(self)

    def _record(self, event: str) -> None:
        """Adds an event. The states call it; clients do not."""
        self._events.append(event)


class OrderState:
    """The State: what an order may do in one status.

    Each request returns the order's next state, so the states decide the transitions. That
    is GoF implementation issue 1 (who defines the state transitions?): here, the states.
    By default every request is refused. A state overrides only the requests it allows, so
    this class is a base class and not a protocol: the states inherit the refusals.

    The five states in this module are all the states an order has. Python does not close a
    class to new subclasses, so that is a fact about this module, which a test checks.
    """

    name: ClassVar[str]

    def pay(self, order: Order) -> OrderState:
        raise self._refused("pay")

    def ship(self, order: Order, tracking_number: str) -> OrderState:
        raise self._refused("ship")

    def fail_delivery(self, order: Order) -> OrderState:
        raise self._refused("record a failed delivery for")

    def deliver(self, order: Order) -> OrderState:
        raise self._refused("deliver")

    def cancel(self, order: Order) -> OrderState:
        raise self._refused("cancel")

    def _refused(self, action: str) -> RequestRefusedError:
        return RequestRefusedError(f"cannot {action} a {self.name} order")


@dataclass(frozen=True)
class Placed(OrderState):
    """A ConcreteState: the order exists and is not paid. It may be paid or cancelled."""

    name: ClassVar[str] = "placed"

    def pay(self, order: Order) -> OrderState:
        order._record("paid")
        return Paid()

    def cancel(self, order: Order) -> OrderState:
        order._record("cancelled")
        return Cancelled()


@dataclass(frozen=True)
class Paid(OrderState):
    """A ConcreteState: paid and waiting in the warehouse. It may be shipped or cancelled."""

    name: ClassVar[str] = "paid"

    def ship(self, order: Order, tracking_number: str) -> OrderState:
        order._record(f"shipped {tracking_number}")
        return Shipped(tracking_number, 0)

    def cancel(self, order: Order) -> OrderState:
        order._record("cancelled, refund issued")
        return Cancelled()


@dataclass(frozen=True)
class Shipped(OrderState):
    """A ConcreteState with its own data: the tracking number and the failed delivery
    attempts of this one shipment.

    Compare `ShippedRules` in stage three, whose data had to live in the order. Here a new
    shipment is a new `Shipped`, so its count starts at zero, and nothing has to remember to
    reset it. When the shipment ends, its data ends with it.
    """

    name: ClassVar[str] = "shipped"
    MAX_ATTEMPTS: ClassVar[int] = 3

    tracking_number: str
    failed_attempts: int

    def fail_delivery(self, order: Order) -> OrderState:
        attempts = self.failed_attempts + 1
        order._record(f"delivery attempt {attempts} failed")
        if attempts == self.MAX_ATTEMPTS:
            order._record("back to the warehouse")
            return Paid()
        return Shipped(self.tracking_number, attempts)

    def deliver(self, order: Order) -> OrderState:
        order._record("delivered")
        return Delivered()


@dataclass(frozen=True)
class Delivered(OrderState):
    """A ConcreteState: the end. Every request is refused."""

    name: ClassVar[str] = "delivered"


@dataclass(frozen=True)
class Cancelled(OrderState):
    """A ConcreteState: the other end. Every request is refused."""

    name: ClassVar[str] = "cancelled"


def _fail_three_times(fail_delivery: Callable[[], None]) -> None:
    for _ in range(3):
        fail_delivery()


def _second_shipment(events: tuple[str, ...]) -> tuple[str, ...]:
    return events[events.index("shipped TR-2"):]


def second_shipment() -> None:
    """Ship, fail three times, ship again and fail once: attempt 4 with the enum, 1 with states."""
    before = EnumOrder()
    before.pay()
    before.ship("TR-1")
    _fail_three_times(before.fail_delivery)
    before.ship("TR-2")
    before.fail_delivery()
    print(f"Enum constants: {listed(before.events)}")
    print(f"  status now: {before.status.name}")

    after = Order()
    after.pay()
    after.ship("TR-1")
    _fail_three_times(after.fail_delivery)
    after.ship("TR-2")
    after.fail_delivery()
    print(f"State objects:  {listed(after.events)}")
    print(f"  state now: {after.state}")


def side_by_side() -> None:
    """The second shipment with both designs: 4, 5, 6 and still shipped; 1, 2, 3 and back."""
    before = EnumOrder()
    before.pay()
    before.ship("TR-1")
    _fail_three_times(before.fail_delivery)
    before.ship("TR-2")
    _fail_three_times(before.fail_delivery)
    print(f"Enum constants: {listed(_second_shipment(before.events))} -> {before.status.name}")

    after = Order()
    after.pay()
    after.ship("TR-1")
    _fail_three_times(after.fail_delivery)
    after.ship("TR-2")
    _fail_three_times(after.fail_delivery)
    print(f"State objects:  {listed(_second_shipment(after.events))} -> {after.state}")


def refused_request() -> None:
    """A shipped order is asked to cancel, and the refusal it inherits says no."""
    order = Order()
    order.pay()
    order.ship("TR-1")
    try:
        order.cancel()
    except RequestRefusedError as refused:
        print(f"Cancel a shipped order: {refused}")
