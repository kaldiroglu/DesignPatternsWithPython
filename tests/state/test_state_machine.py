"""The order as a finite state machine: the table, the start and end states, the guard, and
where each design keeps the table.
"""

import re
from collections.abc import Callable
from dataclasses import fields

import pytest
from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.state.order import transition_table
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
from dev.kaldiroglu.state.order.switching import Status, SwitchingOrder

EVENTS = {"pay", "ship", "fail_delivery", "deliver", "cancel"}


def _delivered() -> Order:
    order = Order()
    order.pay()
    order.ship("TR-1")
    order.deliver()
    return order


def _cancelled() -> Order:
    order = Order()
    order.cancel()
    return order


def _every_request(order: Order) -> list[Callable[[], None]]:
    return [order.pay, lambda: order.ship("TR-2"), order.fail_delivery, order.deliver,
            order.cancel]


def _switching_order_in(state: str) -> SwitchingOrder:
    order = SwitchingOrder()
    match state:
        case "placed":
            pass
        case "paid":
            order.pay()
        case "shipped":
            order.pay()
            order.ship("TR-1")
        case "delivered":
            order.pay()
            order.ship("TR-1")
            order.deliver()
        case "cancelled":
            order.cancel()
    return order


def test_the_table() -> None:
    """the transition-table run prints the order's table: five states, five events"""
    assert by(transition_table.transition_table) == [
        "           pay   ship     fail_delivery               deliver    cancel",
        "placed     paid  -        -                           -          cancelled",
        "paid       -     shipped  -                           -          cancelled",
        "shipped    -     -        shipped; paid on attempt 3  delivered  -",
        "delivered  -     -        -                           -          -",
        "cancelled  -     -        -                           -          -",
    ]


def test_most_of_the_table_is_refusals() -> None:
    """six of the twenty-five cells have a next state; the rest are refusals"""
    rows = by(transition_table.transition_table)[1:6]
    cells = [cell for row in rows for cell in re.split(r"\s{2,}", row)[1:]]

    assert len(cells) == 25
    assert sum(cell != "-" for cell in cells) == 6


def test_one_start_two_ends() -> None:
    """an order starts placed, and no event leaves delivered or cancelled"""
    assert Order().state == Placed()
    assert len(OrderState.__subclasses__()) == 5

    for end in (_delivered(), _cancelled()):
        before = end.state
        for request in _every_request(end):
            with pytest.raises(RequestRefusedError):
                request()
        assert end.state == before


def test_the_guard() -> None:
    """the guard: fail_delivery keeps the order shipped twice, and the third sends it back
    to paid
    """
    order = Order()
    order.pay()
    order.ship("TR-1")
    order.fail_delivery()
    assert order.state.name == "shipped"
    order.fail_delivery()
    assert order.state.name == "shipped"
    order.fail_delivery()
    assert order.state == Paid()


def test_an_event_with_no_transition_is_refused() -> None:
    """a shipped order refuses cancel"""
    order = Order()
    order.pay()
    order.ship("TR-1")

    with pytest.raises(RequestRefusedError, match="^cannot cancel a shipped order$"):
        order.cancel()


def test_the_action_depends_on_the_state_and_the_event() -> None:
    """what an event does depends on the state too: cancel writes a refund only when paid"""
    placed = Order()
    placed.cancel()
    paid = Order()
    paid.pay()
    paid.cancel()

    assert placed.events[-1] == "cancelled"
    assert paid.events[-1] == "cancelled, refund issued"
    assert placed.state == paid.state


def test_the_match_codes_the_same_machine() -> None:
    """stage two's match statements code the same machine for the four events they have"""
    expected = {("placed", "pay"): "paid", ("placed", "cancel"): "cancelled",
                ("paid", "ship"): "shipped", ("paid", "cancel"): "cancelled",
                ("shipped", "deliver"): "delivered"}
    sends = {"pay": SwitchingOrder.pay, "ship": lambda order: order.ship("TR-1"),
             "deliver": SwitchingOrder.deliver, "cancel": SwitchingOrder.cancel}

    for state in transition_table.STATES:
        for event, send in sends.items():
            order = _switching_order_in(state)
            try:
                send(order)
                next_state = order.status.name.lower()
            except RequestRefusedError:
                next_state = "-"
            assert next_state == expected.get((state, event), "-"), f"{state} {event}"


def test_each_method_is_one_column() -> None:
    """in the match design, each method is one column: one event, with a case for every state"""
    matching = [name for name, member in vars(SwitchingOrder).items()
                if callable(member) and "match self._status:" in tidy_code_of(member)]

    assert matching == ["pay", "ship", "deliver", "cancel"]
    for name in matching:
        code = tidy_code_of(getattr(SwitchingOrder, name))
        assert count_of(code, "match self._status:") == 1
        for status in Status:
            assert f"Status.{status.name}" in code, f"{name} has no case for {status.name}"


def test_each_class_is_one_row() -> None:
    """in the State pattern, each class is one row: it defines exactly the events its state
    allows
    """
    rows = {Placed: {"pay", "cancel"}, Paid: {"ship", "cancel"},
            Shipped: {"fail_delivery", "deliver"}, Delivered: set(), Cancelled: set()}

    assert EVENTS <= vars(OrderState).keys(), "the State gives every event a default"
    for state, allowed in rows.items():
        assert EVENTS & vars(state).keys() == allowed, state.__name__
    assert [f.name for f in fields(Shipped)] == ["tracking_number", "failed_attempts"]
