"""The three designs without the pattern: flags, a match, and enum members with rules."""

from enum import Enum

import pytest
from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.state.order import enum_states, flags, switching
from dev.kaldiroglu.state.order.common import RequestRefusedError
from dev.kaldiroglu.state.order.enum_states import EnumOrder, OrderStatus, StatusRules
from dev.kaldiroglu.state.order.flags import FlagOrder
from dev.kaldiroglu.state.order.switching import Status, SwitchingOrder


def _after_shipped_twice(failures: int, *, reset: bool = False) -> EnumOrder:
    """Ship, fail three times, ship again as TR-2 and fail `failures` times."""
    order = EnumOrder()
    order.pay()
    order.ship("TR-1")
    for _ in range(3):
        order.fail_delivery()
    if reset:
        order.failed_attempts = 0    # the line PaidRules.ship does not have
    order.ship("TR-2")
    for _ in range(failures):
        order.fail_delivery()
    return order


def _after_the_second_ship(order: EnumOrder) -> tuple[str, ...]:
    return order.events[order.events.index("shipped TR-2") + 1:]


# ------------------------------------------------------------------ stage one


def test_four_flags_sixteen_combinations() -> None:
    """stage one keeps four boolean flags, which make sixteen combinations for five statuses"""
    flag_values = [value for value in vars(FlagOrder()).values() if isinstance(value, bool)]

    assert len(flag_values) == 4
    assert 2 ** len(flag_values) == 16
    assert len(Status) == 5, "only five of the combinations are real statuses"


def test_flags_work() -> None:
    """stage one works: an order is paid, shipped and delivered"""
    order = FlagOrder()
    order.pay()
    order.ship("TR-1")
    order.deliver()

    assert order.events == ("paid", "shipped TR-1", "delivered")
    with pytest.raises(RequestRefusedError):
        order.cancel()


def test_flags_refund() -> None:
    """stage one refunds a paid order that is cancelled"""
    order = FlagOrder()
    order.pay()
    order.cancel()

    assert order.events == ("paid", "cancelled, refund issued")
    with pytest.raises(RequestRefusedError):
        order.ship("TR-1")


# ------------------------------------------------------------------ stage two


def test_switching_order() -> None:
    """stage two has exactly one status, and refuses what that status does not allow"""
    order = SwitchingOrder()
    assert order.status is Status.PLACED

    order.pay()
    order.ship("TR-1")
    assert order.status is Status.SHIPPED

    with pytest.raises(RequestRefusedError) as refused:
        order.cancel()
    assert str(refused.value) == "cannot cancel a shipped order"

    order.deliver()
    assert order.status is Status.DELIVERED
    assert order.events == ("paid", "shipped TR-1", "delivered")


def test_matches_have_no_wildcard() -> None:
    """stage two's match statements have no wildcard case, so a type checker can report a
    status that one of them leaves out
    """
    code = tidy_code_of(SwitchingOrder)

    assert count_of(code, "match self._status:") == 4, (
        "pay, ship, deliver and cancel each match on the status")
    assert count_of(code, "case _") == 0


# ------------------------------------------------------------------ stage three


def test_enum_first_shipment() -> None:
    """stage three works for the first shipment: three failures send the parcel back"""
    order = EnumOrder()
    order.pay()
    order.ship("TR-1")
    order.fail_delivery()
    order.fail_delivery()
    assert order.status is OrderStatus.SHIPPED

    order.fail_delivery()

    assert order.status is OrderStatus.PAID
    assert order.events[-1] == "back to the warehouse"


def test_enum_second_shipment_has_no_limit() -> None:
    """stage three counts the second shipment's failures as 4, 5 and 6, and the parcel never
    goes back
    """
    order = _after_shipped_twice(3)

    assert _after_the_second_ship(order) == (
        "delivery attempt 4 failed", "delivery attempt 5 failed", "delivery attempt 6 failed")
    assert order.status is OrderStatus.SHIPPED, "still shipped: no limit"

    # And it goes on: the check is == 3, so no later failure reaches it either.
    order.fail_delivery()
    assert order.status is OrderStatus.SHIPPED


def test_the_data_lives_in_the_order() -> None:
    """stage three keeps the shipment's data in the order, because a member is shared"""
    first, second = EnumOrder(), EnumOrder()
    for order in (first, second):
        order.pay()
        order.ship("TR-1")

    assert {"tracking_number", "failed_attempts"} <= vars(first).keys()
    assert len(OrderStatus) == 5
    assert all(vars(status.value) == {} for status in OrderStatus), (
        "no member and no rules object holds data of its own")
    assert first.status is second.status, "one member serves every shipped order"


def test_a_reset_fixes_the_second_shipment() -> None:
    """stage three: setting failed_attempts to 0 before the second shipment fixes the bug"""
    order = _after_shipped_twice(3, reset=True)

    assert _after_the_second_ship(order) == (
        "delivery attempt 1 failed", "delivery attempt 2 failed", "delivery attempt 3 failed",
        "back to the warehouse")
    assert order.status is OrderStatus.PAID


def test_the_tracking_number_outlives_the_shipment() -> None:
    """stage three: back at the warehouse the order is PAID, but it still holds the old
    tracking number
    """
    order = EnumOrder()
    order.pay()
    order.ship("TR-1")
    for _ in range(3):
        order.fail_delivery()

    assert order.status is OrderStatus.PAID
    assert order.tracking_number == "TR-1"
    assert order.failed_attempts == 3


def test_enum_members_have_their_own_rules() -> None:
    """stage three's OrderStatus is an enum, and its members' rules define their own methods"""
    assert issubclass(OrderStatus, Enum)
    paid_rules = type(OrderStatus.PAID.value)

    assert paid_rules is not StatusRules
    assert paid_rules.__base__ is StatusRules
    assert "ship" in vars(paid_rules)
    assert "fail_delivery" in vars(type(OrderStatus.SHIPPED.value))


# ------------------------------------------------------------------ the runs


def test_the_stage_one_run() -> None:
    """stage one's run prints the flags order paid, shipped and delivered"""
    assert by(flags.stage_one) == ["Stage one, four flags:   [paid, shipped TR-1, delivered]"]


def test_the_stage_two_run() -> None:
    """stage two's run prints that the match refuses to cancel a shipped order"""
    assert by(switching.stage_two) == ["Stage two, one switch:   cannot cancel a shipped order"]


def test_the_stage_three_run() -> None:
    """stage three's run prints the first shipment back at the warehouse, then a second
    shipment with attempts 4 to 8
    """
    assert by(enum_states.stage_three) == [
        "Stage three, first shipment:  [paid, shipped TR-1, delivery attempt 1 failed, "
        "delivery attempt 2 failed, delivery attempt 3 failed, back to the warehouse] -> PAID",
        "Stage three, second shipment: [shipped TR-2, delivery attempt 4 failed, "
        "delivery attempt 5 failed, delivery attempt 6 failed, "
        "delivery attempt 7 failed, delivery attempt 8 failed] -> SHIPPED",
        "The count was not reset, so it never equals 3 again: the courier has no limit.",
    ]


def test_the_second_shipment_run() -> None:
    """the second-shipment run prints the second shipment's failures as attempts 4 to 8"""
    assert by(enum_states.second_shipment) == [
        "Stage three, second shipment: [shipped TR-2, delivery attempt 4 failed, "
        "delivery attempt 5 failed, delivery attempt 6 failed, "
        "delivery attempt 7 failed, delivery attempt 8 failed] -> SHIPPED",
        "The count was not reset, so it never equals 3 again: the courier has no limit.",
    ]
