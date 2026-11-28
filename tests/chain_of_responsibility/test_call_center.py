"""The call center: standard, then gold, then VIP. A higher desk also serves lower customers,
so more than one desk may answer a call, and the order of the desks decides which one does.
"""

from printed import by

from dev.kaldiroglu.chain_of_responsibility.call_center import desks
from dev.kaldiroglu.chain_of_responsibility.call_center.desks import (
    CallTaker,
    Customer,
    GoldCallTaker,
    GoldCustomer,
    StandardCallTaker,
    StandardCustomer,
    VipCallTaker,
    VipCustomer,
    standard_first,
    three_customers,
)


def _desks_and_answers(first: CallTaker, customer: Customer) -> list[str]:
    """The desks the customer reached, and the answer, in the order they were printed."""
    return [line for line in by(lambda: first.answer(customer))
            if line.endswith("received a customer.") or line.startswith("Answer:")]


def test_standard() -> None:
    """a standard customer is answered by the standard desk"""
    assert _desks_and_answers(standard_first(), StandardCustomer()) == [
        "StandardCallTaker received a customer.",
        "Answer: Here is your answer!",
    ]


def test_gold() -> None:
    """a gold customer passes the standard desk and is answered by the gold desk"""
    assert _desks_and_answers(standard_first(), GoldCustomer()) == [
        "StandardCallTaker received a customer.",
        "GoldCallTaker received a customer.",
        "Answer: Here is your GOLD answer!",
    ]


def test_vip() -> None:
    """a VIP customer passes two desks and gets the VIP answer"""
    assert _desks_and_answers(standard_first(), VipCustomer()) == [
        "StandardCallTaker received a customer.",
        "GoldCallTaker received a customer.",
        "VipCallTaker received a customer.",
        "Answer: Here is your VIP answer!",
    ]


def test_higher_desks_serve_lower_customers() -> None:
    """a higher desk serves lower customers: without the standard desk, gold answers a
    standard customer
    """
    gold_first = GoldCallTaker(VipCallTaker())
    assert _desks_and_answers(gold_first, StandardCustomer()) == [
        "GoldCallTaker received a customer.",
        "Answer: Here is your GOLD answer!",
    ]
    vip_only = VipCallTaker()
    for customer in three_customers():
        assert "Answer: Here is your VIP answer!" in _desks_and_answers(vip_only, customer)


def test_the_order_matters() -> None:
    """the order matters: with the VIP desk first, it answers all three customers"""
    lines = by(desks.vip_first)

    assert lines.count("Answer: Here is your VIP answer!") == 3
    assert "GoldCallTaker received a customer." not in lines
    assert "StandardCallTaker received a customer." not in lines


def test_no_desk_can_answer() -> None:
    """a customer no desk serves reaches the end of the chain and is told so, with no
    exception
    """
    first = StandardCallTaker(GoldCallTaker())

    assert "Answer: No desk can answer you." in by(lambda: first.answer(VipCustomer()))


def test_the_vip_desk_is_last() -> None:
    """the VIP desk is the end of the chain and has no next desk"""
    assert VipCallTaker().next_desk is None


def test_call_center_output() -> None:
    """the call-center run prints each customer reaching the first desk that serves them,
    one blank line per customer
    """
    assert by(desks.call_center) == [
        "StandardCallTaker received a customer.",
        "Standard customer: asking a question.",
        "Answer: Here is your answer!",
        "",
        "StandardCallTaker received a customer.",
        "GoldCallTaker received a customer.",
        "Gold customer: asking a GOLD question.",
        "Answer: Here is your GOLD answer!",
        "",
        "StandardCallTaker received a customer.",
        "GoldCallTaker received a customer.",
        "VipCallTaker received a customer.",
        "VIP customer: asking a VIP question.",
        "Answer: Here is your VIP answer!",
        "",
    ]


def test_vip_first_output() -> None:
    """the vip-first run prints the VIP desk answering all three customers"""
    assert by(desks.vip_first) == [
        "VipCallTaker received a customer.",
        "Standard customer: asking a question.",
        "Answer: Here is your VIP answer!",
        "",
        "VipCallTaker received a customer.",
        "Gold customer: asking a GOLD question.",
        "Answer: Here is your VIP answer!",
        "",
        "VipCallTaker received a customer.",
        "VIP customer: asking a VIP question.",
        "Answer: Here is your VIP answer!",
        "",
    ]
