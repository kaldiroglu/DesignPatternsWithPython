"""The three homework solutions: a payment gateway, an old cursor and two instruments."""

import collections.abc
from decimal import Decimal

import pytest
from printed import by, held_by

from dev.kaldiroglu.adapter.hw import iteration, payments, telemetry
from dev.kaldiroglu.adapter.hw.iteration import ArrayCursor, Cursor, CursorIteratorAdapter
from dev.kaldiroglu.adapter.hw.payments import (
    LegacyGateway,
    LegacyGatewayAdapter,
    PaymentDeclinedError,
    PaymentProcessor,
    to_cents,
)
from dev.kaldiroglu.adapter.hw.telemetry import (
    CelsiusSensor,
    FahrenheitProbe,
    KelvinThermometer,
    PluggableSensorAdapter,
)

# Homework 1: three differences, and only one of them is about method names


@pytest.fixture
def gateway() -> LegacyGateway:
    return LegacyGateway()


@pytest.fixture
def processor(gateway: LegacyGateway) -> PaymentProcessor:
    return LegacyGatewayAdapter(gateway)


def test_a_charge_returns_the_reference(gateway: LegacyGateway,
                                        processor: PaymentProcessor) -> None:
    """a charge that succeeds returns the gateway's reference"""
    assert processor.charge("cust-1", Decimal("249.99")) == "TXN-1000"
    assert gateway.call_count == 1
    assert isinstance(processor, PaymentProcessor)


def test_lira_become_cents(gateway: LegacyGateway, processor: PaymentProcessor) -> None:
    """lira become cents, rounded half up, once and in one place"""
    assert to_cents(Decimal("10.005")) == 1001
    assert to_cents(Decimal("10.004")) == 1000

    processor.charge("cust-1", Decimal("10.005"))
    processor.charge("cust-1", Decimal("10.004"))
    assert gateway.call_count == 2, "both were accepted, so both converted cleanly"


def test_a_status_code_becomes_an_exception(processor: PaymentProcessor) -> None:
    """a status code becomes an exception, with the code and a message"""
    with pytest.raises(PaymentDeclinedError) as declined:
        processor.charge("cust-1", Decimal("5000.00"))

    assert declined.value.provider_code == LegacyGateway.INSUFFICIENT_FUNDS
    assert str(declined.value) == "insufficient funds"
    assert isinstance(declined.value, RuntimeError)


def test_an_unknown_customer_is_declined(processor: PaymentProcessor) -> None:
    """an unknown customer is declined, not silently accepted"""
    with pytest.raises(PaymentDeclinedError) as declined:
        processor.charge("", Decimal("10.00"))

    assert declined.value.provider_code == LegacyGateway.UNKNOWN_CUSTOMER


def test_an_unknown_code_is_still_a_failure() -> None:
    """a code the adapter has never seen is still a failure"""

    class OddGateway(LegacyGateway):
        def submit_txn(self, cust_id: str, amount_in_cents: int, out: list[str]) -> None:
            out[0] = "99"

    with pytest.raises(PaymentDeclinedError) as declined:
        LegacyGatewayAdapter(OddGateway()).charge("cust-1", Decimal("1.00"))

    assert declined.value.provider_code == 99
    assert "code 99" in str(declined.value)


def test_refunds_go_through_the_same_translation(processor: PaymentProcessor) -> None:
    """a refund of a real reference succeeds, and a refund of anything else is declined"""
    reference = processor.charge("cust-1", Decimal("10.00"))
    processor.refund(reference, Decimal("10.00"))

    with pytest.raises(PaymentDeclinedError):
        processor.refund("not-a-reference", Decimal("10.00"))


def test_payments_run() -> None:
    """one charge that succeeds and two that are declined"""
    assert by(payments.three_charges) == [
        "charged, reference: TXN-1000",
        "declined: insufficient funds (code 51)",
        "declined: unknown customer (code 14)",
        "",
        "The application deals in Decimal and exceptions. The gateway deals",
        "in integer cents, status codes and an out-parameter list.",
        "",
        "Only one of those three mismatches was about method names.",
    ]


# Homework 2: the cursor's methods map; remove has nothing to map onto

NAMES = ["Ayse", "Bora", "Cem"]


def adapted() -> CursorIteratorAdapter[str]:
    return CursorIteratorAdapter(ArrayCursor(NAMES))


def test_the_old_operations_map_onto_the_new_one() -> None:
    """`__next__` gives every item in order, then raises `StopIteration`"""
    iterator = adapted()

    assert [next(iterator), next(iterator), next(iterator)] == NAMES
    with pytest.raises(StopIteration):
        next(iterator)


def test_every_tool_that_takes_an_iterable_works() -> None:
    """a `for` loop, `list()` and `zip()` all read the adapted cursor"""
    collected = []
    for name in adapted():
        collected.append(name)

    assert collected == NAMES
    assert list(adapted()) == NAMES
    assert list(zip(adapted(), adapted())) == [(name, name) for name in NAMES]


def test_running_off_the_end_raises_what_the_protocol_asks() -> None:
    """not the cursor's `IndexError`, but `StopIteration`: the target's rules win"""
    with pytest.raises(IndexError):
        ArrayCursor([]).next_element()
    with pytest.raises(StopIteration):
        next(CursorIteratorAdapter(ArrayCursor([])))


def test_remove_cannot_be_adapted() -> None:
    """remove cannot be adapted, and says so instead of doing nothing"""
    with pytest.raises(TypeError, match="no such operation"):
        adapted().remove()


def test_the_adapter_is_a_real_iterator() -> None:
    """the adapter is an iterator; the cursor is not"""
    assert isinstance(adapted(), collections.abc.Iterator)
    assert not isinstance(ArrayCursor(NAMES), collections.abc.Iterator)
    assert not isinstance(ArrayCursor(NAMES), collections.abc.Iterable)
    assert isinstance(ArrayCursor(NAMES), Cursor)


def test_iteration_run() -> None:
    """the cursor read as an iterator, in a loop, and the operation that does not fit"""
    assert by(iteration.read_a_cursor) == [
        "read through Iterator: [Ayse, Bora, Cem]",
        "for-each over the adaptee: Ayse Bora Cem ",
        "",
        "-- the operation that cannot be adapted --",
        "  a Cursor cannot remove: the adaptee has no such operation",
        "",
        "The cursor's two methods mapped onto one. remove had nothing to map onto,",
        "and the honest answer is to throw rather than to do nothing quietly.",
        "",
        "GoF consequence 1 (how much adapting does Adapter do?), p. 142: the amount",
        "of work an adapter does depends on how similar the Target interface is",
        "to the Adaptee's.",
    ]


# Homework 3: one adapter class, any number of instruments


def test_fahrenheit_becomes_celsius() -> None:
    """Fahrenheit becomes Celsius"""
    sensor = PluggableSensorAdapter.of(FahrenheitProbe("outside", 212))

    assert sensor.name == "outside"
    assert sensor.read_celsius() == pytest.approx(100.0, abs=1e-9)


def test_kelvin_becomes_celsius() -> None:
    """kelvin becomes Celsius"""
    sensor = PluggableSensorAdapter.of(KelvinThermometer("K-9", 373.15))

    assert sensor.name == "K-9"
    assert sensor.read_celsius() == pytest.approx(100.0, abs=1e-9)


def test_later_readings_show_through() -> None:
    """the adapter holds the instrument, so a later reading shows through"""
    probe = FahrenheitProbe("outside", 212)
    sensor = PluggableSensorAdapter.of(probe)

    assert sensor.read_celsius() == pytest.approx(100.0, abs=1e-9)
    probe.set(32)
    assert sensor.read_celsius() == pytest.approx(0.0, abs=1e-9)


def test_two_unrelated_instruments_read_the_same_way() -> None:
    """two unrelated instruments read as one kind of sensor"""
    dashboard: list[CelsiusSensor] = [
        PluggableSensorAdapter.of(FahrenheitProbe("outside", 32)),
        PluggableSensorAdapter.of(KelvinThermometer("K-9", 273.15)),
    ]

    for sensor in dashboard:
        assert isinstance(sensor, CelsiusSensor)
        assert sensor.read_celsius() == pytest.approx(0.0, abs=1e-9)


def test_one_adapter_class_holds_no_instrument() -> None:
    """the adapter holds only functions, and no instrument"""
    for instrument in (FahrenheitProbe("outside", 32), KelvinThermometer("K-9", 273.15)):
        held = held_by(PluggableSensorAdapter.of(instrument))
        assert len(held) == 2
        assert all(callable(each) for each in held)
        assert not any(isinstance(each, (FahrenheitProbe, KelvinThermometer)) for each in held)


def test_telemetry_run() -> None:
    """two instruments on one dashboard, before and after their readings change"""
    assert by(telemetry.two_instruments) == [
        "outside  100.00 C",
        "K-9        0.00 C",
        "",
        "after the instruments move:",
        "outside    0.00 C",
        "K-9      100.00 C",
        "",
        "Two instruments with nothing in common — different names, different",
        "units, no shared supertype — behind one interface and ONE adapter",
        "class. A third instrument is two lambdas, not a new class.",
        "",
        "The price: nothing names the adaptee any more, so no type check",
        "can show that the right conversion went with the right probe.",
    ]
