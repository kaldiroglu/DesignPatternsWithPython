"""The three Facade homework solutions: a checkout that undoes a half-done order, two report
facades of which only one helps, and a converter whose knowledge is the order of six calls.
"""

import inspect
import typing
from decimal import Decimal

import pytest
from printed import by, held_by

from dev.kaldiroglu.facade.hw import checkout, reporting, transcode
from dev.kaldiroglu.facade.hw.checkout import (
    CheckoutFacade,
    InventoryService,
    OrderResult,
    PaymentService,
    ReceiptService,
    ShippingService,
)
from dev.kaldiroglu.facade.hw.reporting import (
    LeakyReportFacade,
    PdfRenderer,
    QueryEngine,
    QueryPlan,
    ReportFacade,
    ResultSetCursor,
)
from dev.kaldiroglu.facade.hw.transcode import (
    AudioDecoder,
    Demuxer,
    Encoder,
    Muxer,
    Pipeline,
    Scaler,
    VideoConverter,
    VideoDecoder,
)


def named_types(hints: dict[str, object]) -> set[object]:
    """Every type the hints name, with each union taken apart: `A | None` names `A`."""
    names: set[object] = set()
    pending = list(hints.values())
    while pending:
        hint = pending.pop()
        names.add(hint)
        pending.extend(typing.get_args(hint))
    return names


def classes_of(module: object) -> set[type]:
    """The classes a module defines itself."""
    return {value for value in vars(module).values()
            if inspect.isclass(value) and value.__module__ == getattr(module, "__name__")}


# ------------------------------------------------------------------ homework 1: checkout


class Shop:
    """The four services and the facade over them, for one test."""

    def __init__(self) -> None:
        self.inventory = InventoryService()
        self.payments = PaymentService()
        self.shipping = ShippingService()
        self.receipts = ReceiptService()
        self.checkout = CheckoutFacade(self.inventory, self.payments, self.shipping,
                                       self.receipts)


@pytest.fixture
def shop() -> Shop:
    return Shop()


def test_the_happy_path_is_one_call(shop: Shop) -> None:
    """one call across four subsystems"""
    result = shop.checkout.place_order("c-1", "SKU-100", 1, Decimal("49.90"), "Kadikoy")

    assert result == OrderResult(True, "PAY-1", "SHIP-1")
    assert shop.receipts.sent == ("c-1/PAY-1/SHIP-1",)


def test_out_of_stock_touches_nothing_else(shop: Shop) -> None:
    """a failure before anything happened touches nothing else"""
    result = shop.checkout.place_order("c-1", "SKU-200", 1, Decimal("10.00"), "Kadikoy")

    assert result == OrderResult.failed("out of stock: SKU-200")
    assert shop.payments.charges == 0, "no payment was tried"
    assert shop.inventory.reservations == 0


def test_a_declined_payment_releases_the_stock(shop: Shop) -> None:
    """a declined payment releases the stock the facade had already reserved"""
    result = shop.checkout.place_order("c-1", "SKU-100", 1, Decimal("5000.00"), "Kadikoy")

    assert not result.placed
    assert result.failure is not None and "declined" in result.failure
    assert shop.inventory.reservations == 0, "the reservation was given back"


def test_a_shipping_failure_undoes_both_earlier_steps(shop: Shop) -> None:
    """a shipping failure refunds the charge and releases the stock, and sends no receipt"""
    result = shop.checkout.place_order("c-1", "SKU-100", 1, Decimal("49.90"), "   ")

    assert result == OrderResult.failed("no delivery address")
    assert shop.payments.charges == 1
    assert shop.payments.refunds == 1, "the charge was refunded"
    assert shop.inventory.reservations == 0, "and the stock released"
    assert shop.receipts.sent == (), "and no receipt went out"


def test_the_client_names_nothing_from_the_subsystem() -> None:
    """`place_order` takes strings, a number and a `Decimal`, and returns `OrderResult`:
    no type of the checkout module but the result"""
    hints = typing.get_type_hints(CheckoutFacade.place_order)
    result_type = hints.pop("return")

    assert result_type is OrderResult
    assert not named_types(hints) & classes_of(checkout)


# ------------------------------------------------------------------ homework 2: reporting

SUBSYSTEM = {QueryPlan, ResultSetCursor, QueryEngine, PdfRenderer}


def names_a_subsystem_type(facade: type) -> bool:
    """Whether a public method of `facade` takes or returns a subsystem type."""
    for name, method in inspect.getmembers(facade, inspect.isfunction):
        if not name.startswith("_") and named_types(typing.get_type_hints(method)) & SUBSYSTEM:
            return True
    return False


def test_both_facades_give_the_same_report() -> None:
    """both facades give the same bytes"""
    leaky = LeakyReportFacade()
    cursor = leaky.run(leaky.plan_for("orders", "month = 7", 100))
    rows = []
    while cursor.advance():
        rows.append(cursor.current())
    via_leaky = leaky.to_pdf("orders — monthly", rows)

    assert ReportFacade().monthly_report("orders", "month = 7", 100) == via_leaky


def test_only_one_is_a_facade() -> None:
    """the leaky one makes its callers name the subsystem; the real one does not, and it
    can be made without naming a subsystem class"""
    assert names_a_subsystem_type(LeakyReportFacade)
    assert not names_a_subsystem_type(ReportFacade)
    assert ReportFacade().monthly_report("orders", "all", 10)


def test_the_cursor_protocol_is_in_one_place() -> None:
    """the facade reads every row with `advance` before `current`: a title and every row"""
    report = ReportFacade().monthly_report("orders", "all", 10).decode()
    rows = QueryEngine().execute(QueryPlan("orders", "all", 10)).row_count

    assert report.splitlines() == ["orders — monthly",
                                   *(f"orders row {number}" for number in range(1, rows + 1))]


# ------------------------------------------------------------------ homework 3: transcode

STEPS = ["demux", "decode_audio", "decode_video", "scale", "encode", "mux"]


def test_one_call_becomes_six_in_the_only_order_that_works() -> None:
    """one call, and each subsystem object it holds does its step once, in order"""
    pipeline = Pipeline()
    converter = VideoConverter(pipeline)
    converter.convert("in.mov", "out.mp4")

    assert list(pipeline.steps) == STEPS
    assert len(held_by(converter)) == len(pipeline.steps)


def test_a_wrong_order_is_not_refused() -> None:
    """a wrong order is not refused: each class does its step whenever it is called"""
    pipeline = Pipeline()

    # Mux first and demux last: the reverse of the order that works.
    Muxer(pipeline).mux()
    Encoder(pipeline).encode()
    Scaler(pipeline).scale()
    VideoDecoder(pipeline).decode_video()
    AudioDecoder(pipeline).decode_audio()
    Demuxer(pipeline).demux()

    assert pipeline.steps == (
        "mux", "encode", "scale", "decode_video", "decode_audio", "demux")


def test_the_order_rules() -> None:
    """demux comes first and mux last; decode before scale, scale before encode"""
    pipeline = Pipeline()
    VideoConverter(pipeline).convert("in.mov", "out.mp4")
    steps = list(pipeline.steps)

    assert steps[0] == "demux"
    assert steps[-1] == "mux"
    assert steps.index("decode_video") < steps.index("scale"), "decode before scale"
    assert steps.index("scale") < steps.index("encode"), "scale before encode"


def test_the_caller_names_the_facade_and_nothing_else() -> None:
    """`convert` takes two strings"""
    hints = typing.get_type_hints(VideoConverter.convert)

    assert hints == {"source": str, "target": str, "return": type(None)}


# ------------------------------------------------------------------ the runs


def test_the_checkout_run() -> None:
    """three orders, then what is left held, charged and sent"""
    assert by(checkout.three_orders) == [
        "OrderResult(placed=True, payment_reference='PAY-1', shipment_reference='SHIP-1', "
        "failure=None)",
        "OrderResult(placed=False, payment_reference=None, shipment_reference=None, "
        "failure='out of stock: SKU-200')",
        "OrderResult(placed=False, payment_reference=None, shipment_reference=None, "
        "failure='payment declined: over the limit')",
        "",
        "reservations still held : 1",
        "charges / refunds       : 1 / 0",
        "receipts sent           : 1",
        "",
        "One reservation, for the order that succeeded. The declined payment",
        "did not leave stock held — the facade put it back.",
        "",
        "That is the part of this exercise worth arguing about: a facade over",
        "several subsystems inherits responsibility for partial failure, and",
        "the alternative is every caller knowing how to undo a reservation.",
    ]


def test_the_reporting_run() -> None:
    """the same bytes from both facades"""
    assert by(reporting.two_facades) == [
        "same bytes: True",
        "",
        "Both produce the same report. Only one of them let the caller be",
        "written without importing QueryPlan, ResultSetCursor, or the rule",
        "that advance() comes before current().",
        "",
        "A facade is judged by what its clients have to name.",
    ]


def test_the_transcode_run() -> None:
    """one call, and the six steps it made"""
    assert by(transcode.one_call) == [
        "one call became: [demux, decode_audio, decode_video, scale, encode, mux]",
        "",
        "Six subsystem classes, each easy. The hard part is that they only",
        "work in one order, and nothing in their interfaces says so.",
        "",
        "That is the most valuable thing a facade can absorb: knowledge a",
        "client could not have discovered from the subsystem itself.",
    ]
