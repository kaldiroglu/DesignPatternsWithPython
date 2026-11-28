"""The order with State objects: five frozen dataclasses, each returning the next state."""

from collections.abc import Callable
from dataclasses import fields, is_dataclass

import pytest
from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.state.order import solution
from dev.kaldiroglu.state.order.common import RequestRefusedError
from dev.kaldiroglu.state.order.solution import (
    Cancelled,
    Delivered,
    Order,
    OrderState,
    Paid,
    Placed,
    Shipped,
)

EVENTS = ("pay", "ship", "fail_delivery", "deliver", "cancel")


def _second_shipment_failed_three_times() -> Order:
    order = Order()
    order.pay()
    order.ship("TR-1")
    for _ in range(3):
        order.fail_delivery()
    order.ship("TR-2")
    for _ in range(3):
        order.fail_delivery()
    return order


def _every_request(order: Order) -> list[Callable[[], None]]:
    return [order.pay, lambda: order.ship("TR-2"), order.fail_delivery, order.deliver,
            order.cancel]


def test_the_second_shipment_has_three_attempts() -> None:
    """State objects count the second shipment's failures as 1, 2 and 3, and the parcel
    goes back
    """
    order = _second_shipment_failed_three_times()

    assert order.events[order.events.index("shipped TR-2") + 1:] == (
        "delivery attempt 1 failed", "delivery attempt 2 failed", "delivery attempt 3 failed",
        "back to the warehouse")
    assert order.state == Paid()


def test_a_new_shipment_starts_at_zero() -> None:
    """a new shipment is a new Shipped with zero attempts"""
    order = Order()
    order.pay()
    order.ship("TR-1")
    assert order.state == Shipped("TR-1", 0)

    order.fail_delivery()
    assert order.state == Shipped("TR-1", 1)
    assert Shipped.MAX_ATTEMPTS == 3


def test_the_happy_path() -> None:
    """an order that is paid, shipped and delivered goes through the right states"""
    order = Order()
    assert order.state == Placed()
    order.pay()
    order.ship("TR-1")
    order.deliver()

    assert order.state == Delivered()
    assert order.events == ("paid", "shipped TR-1", "delivered")


def test_cancelling() -> None:
    """cancelling a placed order gives no refund, and a paid one gives a refund"""
    placed = Order()
    placed.cancel()
    assert placed.events == ("cancelled",)
    assert placed.state == Cancelled()

    paid = Order()
    paid.pay()
    paid.cancel()
    assert paid.events == ("paid", "cancelled, refund issued")


def test_refused_by_default() -> None:
    """every request is refused until a state allows it, and the state does not change"""
    order = Order()
    order.pay()
    order.ship("TR-1")

    with pytest.raises(RequestRefusedError, match="^cannot cancel a shipped order$"):
        order.cancel()
    assert order.state == Shipped("TR-1", 0)

    order.deliver()
    for request in _every_request(order):
        with pytest.raises(RequestRefusedError):
            request()


def test_the_end_states_override_nothing() -> None:
    """Delivered and Cancelled define none of the five requests themselves"""
    for end in (Delivered, Cancelled):
        assert [name for name in vars(end) if name in EVENTS] == [], end.__name__


def test_five_states_and_only_shipped_has_data() -> None:
    """the state has exactly five subclasses, all frozen dataclasses, and only Shipped has data"""
    states = OrderState.__subclasses__()

    assert states == [Placed, Paid, Shipped, Delivered, Cancelled]
    assert all(is_dataclass(state) and state.__dataclass_params__.frozen for state in states)
    assert [f.name for f in fields(Shipped)] == ["tracking_number", "failed_attempts"], (
        "only Shipped has data")
    assert all(fields(state) == () for state in states if state is not Shipped)


def test_the_context_only_forwards() -> None:
    """the order has no flags, no match and no attribute that belongs to one status"""
    code = tidy_code_of(Order)

    assert count_of(code, "match ") == 0
    assert count_of(code, "bool") == 0
    assert count_of(code, "self.tracking_number") == 0
    assert count_of(code, "failed_attempts") == 0
    assert count_of(code, "self._state =self._state.ship(self,tracking_number)") == 1


# ------------------------------------------------------------------ the runs


def test_the_second_shipment_run() -> None:
    """the run prints attempt 4 for the enum and attempt 1 for State objects"""
    first_shipment = ("paid, shipped TR-1, delivery attempt 1 failed, delivery attempt 2 "
                      "failed, delivery attempt 3 failed, back to the warehouse, shipped TR-2")
    assert by(solution.second_shipment) == [
        f"Enum constants: [{first_shipment}, delivery attempt 4 failed]",
        "  status now: SHIPPED",
        f"State objects:  [{first_shipment}, delivery attempt 1 failed]",
        "  state now: Shipped(tracking_number='TR-2', failed_attempts=1)",
    ]


def test_the_side_by_side_run() -> None:
    """the run prints the second shipment: 4, 5, 6 and still shipped; 1, 2, 3 and back to the
    warehouse
    """
    assert by(solution.side_by_side) == [
        "Enum constants: [shipped TR-2, delivery attempt 4 failed, delivery attempt 5 failed, "
        "delivery attempt 6 failed] -> SHIPPED",
        "State objects:  [shipped TR-2, delivery attempt 1 failed, delivery attempt 2 failed, "
        "delivery attempt 3 failed, back to the warehouse] -> Paid()",
    ]


def test_the_refused_request_run() -> None:
    """the run prints that a shipped order cannot be cancelled"""
    assert by(solution.refused_request) == [
        "Cancel a shipped order: cannot cancel a shipped order"]
