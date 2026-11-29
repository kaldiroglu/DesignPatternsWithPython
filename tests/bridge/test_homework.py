"""The three homework solutions: a statement run, a payment desk and a route planner.

Each one has a test that a reader would want to break first: the spoken medium has no
page, the cash drawer has no second step, and the route kinds never name a map provider.
"""

import inspect
from decimal import Decimal
from typing import get_protocol_members, get_type_hints

import pytest
from printed import by, code_of

from dev.kaldiroglu.bridge.hw import payment_desk, route_planner, statement_run
from dev.kaldiroglu.bridge.hw.payment_desk import (
    BankGateway,
    CashDrawer,
    InstallmentPlan,
    OneOffPayment,
    Payment,
    PaymentProvider,
    Refund,
    Wallet,
)
from dev.kaldiroglu.bridge.hw.route_planner import (
    CheapestRoute,
    FastestRoute,
    InHouseMaps,
    MapProvider,
    RoutePlanner,
    StepFreeRoute,
    VendorMaps,
)
from dev.kaldiroglu.bridge.hw.statement_run import (
    AccountStatement,
    Document,
    DunningLetter,
    HtmlMedium,
    Invoice,
    Medium,
    PlainTextMedium,
    SpokenMedium,
)

# Homework 1: the statement run

ONE_LINE = (("Consultancy, March", "8 days", "24,000.00"),)


def invoice_on(medium: Medium) -> Invoice:
    return Invoice(medium, "4417", "Bora Yilmaz", ONE_LINE, "25,450.00")


def test_one_abstraction_three_implementors() -> None:
    """statement run: one invoice class renders onto three media"""
    assert "<h1>Invoice 4417</h1>" in invoice_on(HtmlMedium()).render()
    assert "Invoice 4417" in invoice_on(PlainTextMedium()).render()
    assert "Document: Invoice 4417." in invoice_on(SpokenMedium()).render()


def test_the_voice_has_no_page() -> None:
    """statement run: the spoken rendering carries no markup and no layout"""
    spoken = invoice_on(SpokenMedium()).render()

    assert "<" not in spoken
    assert "=" not in spoken  # no underlines
    assert "\n" not in spoken  # no lines: a voice has none
    assert "Amount due of 25,450.00." in spoken


def test_no_primitive_is_about_ink() -> None:
    """statement run: every medium can answer every primitive operation, and none of them is
    about paper"""
    primitives = {"heading", "field", "row", "total", "output"}

    assert get_protocol_members(Medium) == primitives


def test_documents_and_media_are_six_classes() -> None:
    """statement run: three documents and three media are six classes, not nine"""
    documents = [Invoice, AccountStatement, DunningLetter]
    media = [HtmlMedium(), PlainTextMedium(), SpokenMedium()]

    assert len(documents) + len(media) == 6
    assert len(documents) * len(media) == 9
    assert all(issubclass(each, Document) for each in documents)
    assert all(isinstance(each, Medium) for each in media)


def test_a_document_holds_only_the_protocol() -> None:
    """statement run: a document never learns which medium it has"""
    assert get_type_hints(Document)["medium"] is Medium


def test_statement_run() -> None:
    assert by(statement_run.one_invoice_three_media) == [
        "--- HTML ---",
        "<h1>Invoice 4417</h1>",
        "<p><b>Customer:</b> Bora Yilmaz</p>",
        "<h2>Items</h2>",
        "<tr><td>Consultancy, March</td><td>8 days</td><td>24,000.00</td></tr>",
        "<tr><td>Travel</td><td>1 trip</td><td>1,450.00</td></tr>",
        '<p class="total">Amount due: 25,450.00</p>',
        "",
        "--- plain text ---",
        "Invoice 4417",
        "============",
        "Customer:          Bora Yilmaz",
        "Items",
        "-----",
        "  Consultancy, March   8 days   24,000.00",
        "  Travel   1 trip   1,450.00",
        "AMOUNT DUE:        25,450.00",
        "",
        "--- spoken ---",
        "Document: Invoice 4417. Customer, Bora Yilmaz. Section: Items. Line: Consultancy, March, 8 days, 24,000.00. Line: Travel, 1 trip, 1,450.00. Amount due of 25,450.00.",
        "",
        "--- a different document, the same three media ---",
        "Document: Payment reminder. Customer, Bora Yilmaz. Invoice, 4417. Days overdue, 34. Amount outstanding of 25,450.00.",
        "",
        "3 documents + 3 media = 6 classes, not 3 x 3 = 9.",
        "A fourth medium is one class, and no document is touched.",
    ]


# Homework 2: the payment desk

THOUSAND = Decimal("1000.00")


def providers() -> list[PaymentProvider]:
    return [BankGateway(), Wallet(), CashDrawer()]


def test_one_rule_every_provider() -> None:
    """payment desk: one rounding rule, the same three installments on every provider"""
    for provider in providers():
        receipts = InstallmentPlan(provider, 3).collect(THOUSAND)

        assert [receipt.amount for receipt in receipts] == [
            Decimal("333.34"), Decimal("333.33"), Decimal("333.33")]
        assert sum(receipt.amount for receipt in receipts) == THOUSAND
        assert all(receipt.provider == provider.name for receipt in receipts)


def test_cash_has_no_hold() -> None:
    """payment desk: cash collapses the two steps, and the abstraction cannot tell"""
    assert not BankGateway().authorize(THOUSAND).settled  # the money has not moved yet
    assert CashDrawer().authorize(THOUSAND).settled  # it is in the drawer

    # Both still answer capture, so OneOffPayment is written once.
    assert OneOffPayment(BankGateway()).collect(THOUSAND)[0].amount == THOUSAND
    assert OneOffPayment(CashDrawer()).collect(THOUSAND)[0].amount == THOUSAND


def test_no_capability_booleans() -> None:
    """payment desk: no primitive operation asks which provider it is talking to"""
    for member in get_protocol_members(PaymentProvider):
        attribute = inspect.getattr_static(PaymentProvider, member)
        function = attribute.fget if isinstance(attribute, property) else attribute
        returned = get_type_hints(function).get("return")
        assert returned is not bool, (
            f"{member} returns a bool the abstraction would branch on, "
            "which is 'which implementation are you?' in disguise")


def test_refunds_too() -> None:
    """payment desk: refunds run through the same bridge"""
    receipts = Refund(Wallet(), "WLT-1").collect(Decimal("250.00"))

    assert len(receipts) == 1
    assert receipts[0].amount == Decimal("-250.00")
    assert receipts[0].reference == "WLT-1-R"


def test_kinds_and_providers_are_six_classes() -> None:
    """payment desk: three payment kinds and three providers are six classes, not nine"""
    kinds = [OneOffPayment, InstallmentPlan, Refund]

    assert len(kinds) + len(providers()) == 6
    assert len(kinds) * len(providers()) == 9
    assert all(issubclass(each, Payment) for each in kinds)
    assert get_type_hints(Payment.__init__)["provider"] is PaymentProvider


def test_two_installments_minimum() -> None:
    """payment desk: an installment plan of one is a mistake, and says so"""
    with pytest.raises(ValueError):
        InstallmentPlan(Wallet(), 1)


def test_payment_desk_run() -> None:
    assert by(payment_desk.one_rule_three_providers) == [
        "A one-off payment of 1000.00:",
        "  [Receipt(reference='BANK-1', amount=Decimal('1000.00'), provider='bank')]",
        "  [Receipt(reference='WLT-1', amount=Decimal('1000.00'), provider='wallet')]",
        "  [Receipt(reference='CASH-1', amount=Decimal('1000.00'), provider='cash')]",
        "",
        "The same 1000.00 in three installments — one rounding rule, three providers:",
        "  bank    [333.34, 333.33, 333.33]  sum 1000.00",
        "  wallet  [333.34, 333.33, 333.33]  sum 1000.00",
        "  cash    [333.34, 333.33, 333.33]  sum 1000.00",
        "",
        "Cash never authorized anything — its authorize() took the money and",
        "its capture() did nothing. InstallmentPlan cannot tell, and must not.",
    ]


# Homework 3: the route planner

HUBS = ["Uskudar", "Sisli"]
FROM, TO = "Kadikoy", "Levent"


def test_the_same_rules_over_two_providers() -> None:
    """route planner: the same routing code gives different answers on different maps"""
    in_house = FastestRoute(InHouseMaps()).plan(FROM, TO, HUBS)
    vendor = FastestRoute(VendorMaps()).plan(FROM, TO, HUBS)

    assert in_house.stops == vendor.stops == ("Kadikoy", "Uskudar", "Levent")
    assert (in_house.seconds, vendor.seconds) == (2100, 1620)


def test_three_kinds_three_preferences() -> None:
    """route planner: each route kind prefers something different on the same map"""
    maps = InHouseMaps()

    assert FastestRoute(maps).plan(FROM, TO, HUBS).seconds == 2100
    assert CheapestRoute(maps).plan(FROM, TO, HUBS).toll_minor == 700
    assert StepFreeRoute(maps).plan(FROM, TO, HUBS).step_free


def test_the_vendor_knows_about_the_steps() -> None:
    """route planner: better survey data changes which route is step-free, and the planner
    follows"""
    # In-house believes Uskudar > Levent is step-free; the vendor surveyed it and it is not.
    assert InHouseMaps().step_free("Uskudar", "Levent")
    assert not VendorMaps().step_free("Uskudar", "Levent")

    in_house = StepFreeRoute(InHouseMaps()).plan(FROM, TO, HUBS)
    vendor = StepFreeRoute(VendorMaps()).plan(FROM, TO, HUBS)

    assert in_house.stops == ("Kadikoy", "Uskudar", "Levent")
    assert vendor.stops == ("Kadikoy", "Sisli", "Levent")
    assert in_house.step_free and vendor.step_free


def test_no_provider_reaches_the_abstraction() -> None:
    """route planner: swapping the provider is one line, and it is not in the abstraction;
    no route kind names a concrete provider, and the abstraction holds only the protocol"""
    for kind in (RoutePlanner, FastestRoute, CheapestRoute, StepFreeRoute):
        code = code_of(kind)
        for provider in (InHouseMaps, VendorMaps):
            assert provider.__name__ not in code, f"{kind.__name__} names {provider.__name__}"

    assert get_type_hints(RoutePlanner.__init__)["maps"] is MapProvider


def test_unknown_legs_are_rejected() -> None:
    """route planner: a leg the map has never heard of fails loudly rather than guessing"""
    with pytest.raises(ValueError):
        FastestRoute(InHouseMaps()).plan("Kadikoy", "Ankara", [])


def test_route_planner_run() -> None:
    assert by(route_planner.change_provider) == [
        "--- in-house ---",
        "  fastest    Kadikoy > Uskudar > Levent  [2100s, 900 toll, step-free]",
        "  cheapest   Kadikoy > Sisli > Levent  [2700s, 700 toll, steps]",
        "  step-free  Kadikoy > Uskudar > Levent  [2100s, 900 toll, step-free]",
        "--- vendor ---",
        "  fastest    Kadikoy > Uskudar > Levent  [1620s, 900 toll, steps]",
        "  cheapest   Kadikoy > Sisli > Levent  [2520s, 700 toll, step-free]",
        "  step-free  Kadikoy > Sisli > Levent  [2520s, 700 toll, step-free]",
        "",
        "Different answers, identical routing code. The only line that changed",
        "between the two blocks above is the one that chose a provider.",
    ]
