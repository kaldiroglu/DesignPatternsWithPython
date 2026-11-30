"""The four Proxy homework solutions: a caching proxy, a remote proxy, a smart reference,
and a license proxy that is three kinds at once. Each is checked by counting what reached
the real subject.
"""

from collections.abc import Iterator
from typing import get_protocol_members, get_type_hints

import pytest
from printed import by, held_by, tidy_code_of

from dev.kaldiroglu.proxy.hw import license as license_proxy
from dev.kaldiroglu.proxy.hw import pricing, remote, vault
from dev.kaldiroglu.proxy.hw.license import (
    Application,
    ApplicationStateError,
    LicenseProxy,
    LicenseServer,
    NoLicenseAvailableError,
    VlsiDesigner,
)
from dev.kaldiroglu.proxy.hw.pricing import (
    CachingPriceProxy,
    ManualClock,
    Money,
    PriceService,
    SupplierPriceService,
)
from dev.kaldiroglu.proxy.hw.remote import (
    InventoryService,
    Link,
    RemoteCallFailedError,
    RemoteInventoryProxy,
    WarehouseInventory,
)
from dev.kaldiroglu.proxy.hw.vault import (
    Document,
    DocumentHandle,
    DocumentStateError,
    StoredDocument,
)

TTL = 60_000
LATENCY = 120
ATTEMPTS = 3


# ------------------------------------------------------------------ homework 1: pricing


class TestCachingProxy:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.supplier = SupplierPriceService()
        self.clock = ManualClock()
        self.proxy = CachingPriceProxy(self.supplier, self.clock, TTL)

    def test_five_identical_requests_cost_one_supplier_call(self) -> None:
        """five identical requests cost one supplier call: four hits and one miss"""
        for _ in range(5):
            self.proxy.price_of("SKU-200")

        assert self.supplier.calls == 1
        assert self.proxy.hits == 4
        assert self.proxy.misses == self.supplier.calls

    def test_the_cached_answer_is_the_suppliers_answer(self) -> None:
        """the cached answer is the supplier's answer"""
        assert self.proxy.price_of("SKU-200") == Money.of("249.00")
        assert self.proxy.price_of("SKU-200") == Money.of("249.00")
        assert str(self.proxy.price_of("SKU-200")) == "249.00"

    def test_a_different_item_is_a_different_question(self) -> None:
        """the cache is keyed by the item"""
        self.proxy.price_of("SKU-100")
        self.proxy.price_of("SKU-200")
        self.proxy.price_of("SKU-100")

        assert self.supplier.calls == 2
        assert self.proxy.hits == 1

    def test_the_entry_expires_when_the_clock_says_so(self) -> None:
        """the entry lapses after the time to live, and no test sleeps"""
        self.proxy.price_of("SKU-200")
        self.clock.advance(TTL - 1)
        self.proxy.price_of("SKU-200")
        assert self.supplier.calls == 1

        self.clock.advance(2)
        self.proxy.price_of("SKU-200")
        assert self.supplier.calls == 2

    def test_invalidation_is_manual(self) -> None:
        """after invalidate, the next request goes to the supplier"""
        self.proxy.price_of("SKU-200")
        self.proxy.invalidate("SKU-200")
        self.proxy.price_of("SKU-200")

        assert self.supplier.calls == 2

    def test_a_proxy_may_answer_without_forwarding(self) -> None:
        """the second request never reaches the supplier, and both satisfy PriceService"""
        self.proxy.price_of("SKU-300")
        after_first = self.supplier.calls
        self.proxy.price_of("SKU-300")

        assert self.supplier.calls == after_first == 1
        assert isinstance(self.proxy, PriceService)
        assert isinstance(self.supplier, PriceService)

    def test_the_run(self) -> None:
        """what the pricing run prints"""
        assert by(pricing.five_requests) == [
            "five requests -> 1 supplier call(s), 4 hit(s)",
            "after the TTL expires -> 2 supplier call(s)",
            "",
            "The saving is real and it is the easy half.",
            "",
            "The hard half is that between the supplier changing a price and",
            "the TTL expiring, this proxy returns a number that is wrong — and",
            "confidently. No pattern fixes that; somebody has to decide how",
            "stale the business can afford to be.",
        ]


# ------------------------------------------------------------------ homework 2: remote


class CountingWarehouse(WarehouseInventory):
    """The warehouse, counting the questions that reach it."""

    def __init__(self) -> None:
        super().__init__()
        self.questions = 0

    def stock_of(self, sku: str) -> int:
        self.questions += 1
        return super().stock_of(sku)


class TestRemoteProxy:
    def test_the_answer_is_the_warehouses_answer(self) -> None:
        """the answer is the warehouse's answer, and the proxy satisfies InventoryService"""
        warehouse = CountingWarehouse()
        inventory = RemoteInventoryProxy(warehouse, Link(LATENCY), ATTEMPTS)

        assert inventory.stock_of("SKU-200") == WarehouseInventory().stock_of("SKU-200")
        assert warehouse.questions == 1
        assert isinstance(inventory, InventoryService)

    def test_one_question_is_one_round_trip(self) -> None:
        """one question, one round trip"""
        link = Link(LATENCY)
        RemoteInventoryProxy(WarehouseInventory(), link, ATTEMPTS).stock_of("SKU-100")

        assert link.round_trips == 1
        assert link.elapsed_millis == LATENCY

    def test_a_loop_costs_a_round_trip_per_pass(self) -> None:
        """a six-line basket costs six round trips"""
        link = Link(LATENCY)
        inventory = RemoteInventoryProxy(WarehouseInventory(), link, ATTEMPTS)

        for sku in remote.BASKET:
            inventory.stock_of(sku)

        assert link.round_trips == len(remote.BASKET) == 6
        assert link.elapsed_millis == len(remote.BASKET) * LATENCY

    def test_the_retry_hides_a_short_outage(self) -> None:
        """after two failures the third attempt answers, and the warehouse is asked
        once"""
        warehouse = CountingWarehouse()
        link = Link(LATENCY).fail_next(2)
        inventory = RemoteInventoryProxy(warehouse, link, ATTEMPTS)

        assert inventory.stock_of("SKU-100") == 42
        assert link.round_trips == 3
        assert warehouse.questions == 1

    def test_a_real_outage_costs_every_attempt_then_fails(self) -> None:
        """a long outage costs all three attempts, then raises"""
        warehouse = CountingWarehouse()
        link = Link(LATENCY).fail_next(5)
        inventory = RemoteInventoryProxy(warehouse, link, ATTEMPTS)

        with pytest.raises(RemoteCallFailedError, match="gave up after 3 attempts"):
            inventory.stock_of("SKU-100")

        assert link.round_trips == ATTEMPTS
        assert link.elapsed_millis == ATTEMPTS * LATENCY
        assert warehouse.questions == 0

    def test_the_signature_says_nothing_about_the_network(self) -> None:
        """the subject has one member, stock_of, which takes a string and returns a
        number: nothing in it warns that the call crosses a network"""
        assert get_protocol_members(InventoryService) == {"stock_of"}
        assert get_type_hints(InventoryService.stock_of) == {"sku": str, "return": int}

    def test_the_run_counts_each_scenario_on_its_own(self) -> None:
        """each scenario of the run counts only its own round trips"""
        printed = by(remote.a_six_line_basket)

        assert "  one call: 1 round trip, 120 ms" in printed
        assert "a six-line basket: 6 round trips, 720 ms total" in printed
        assert "  3 round trips to answer one question" in printed

    def test_the_run(self) -> None:
        """what the remote run prints: the basket's figures include the first call"""
        assert by(remote.a_six_line_basket) == [
            "stock of SKU-200: 7",
            "  one call: 1 round trip, 120 ms",
            "",
            "a six-line basket: 6 round trips, 720 ms total",
            "",
            "Nothing in InventoryService warned that a loop costs a round trip",
            "per iteration. The proxy did its job perfectly — it made a remote",
            "object look local — and that is precisely how the mistake is made.",
            "",
            "The exercise: what would you add to the interface, or to the proxy,",
            "so the caller finds out before production does?",
            "",
            "-- and when the link is down --",
            "stock after two failures: 42",
            "  3 round trips to answer one question",
        ]


# ------------------------------------------------------------------ homework 3: vault


class TestSmartReference:
    @pytest.fixture(autouse=True)
    def setup(self) -> Iterator[None]:
        StoredDocument.reset_opens()
        self.contract = DocumentHandle("contract.txt", "the original terms")
        yield
        StoredDocument.reset_opens()

    def stored_documents(self) -> list[StoredDocument]:
        return [held for held in held_by(self.contract) if isinstance(held, StoredDocument)]

    def test_the_document_is_not_opened_until_somebody_reads_it(self) -> None:
        """acquiring opens nothing; the first read opens the document once"""
        self.contract.acquire()
        assert not self.contract.is_open
        assert StoredDocument.opens_performed == 0
        assert self.stored_documents() == []

        by(self.contract.read)
        by(self.contract.read)

        assert self.contract.is_open
        assert StoredDocument.opens_performed == 1
        assert len(self.stored_documents()) == 1

    def test_two_holders_two_closes_one_real_close(self) -> None:
        """two holders, two closes, one real close"""
        self.contract.acquire()
        self.contract.acquire()
        by(self.contract.read)
        assert self.contract.holders == 2

        first = by(self.contract.close)
        assert self.contract.is_open
        assert self.contract.holders == 1

        second = by(self.contract.close)
        assert not self.contract.is_open
        assert self.contract.holders == 0
        assert (first, second) == ([], ["  [disk] closed contract.txt"])

    def test_a_second_writer_is_refused(self) -> None:
        """a second writer is refused rather than writing over the first"""
        self.contract.acquire()
        self.contract.lock_for_writing("Ayse")
        by(lambda: self.contract.write_as("Ayse", "the amended terms"))

        with pytest.raises(DocumentStateError, match="being edited by Ayse"):
            self.contract.write("Bora's version")

        self.contract.unlock("Ayse")
        assert self.contract.read() == "the amended terms"

    def test_the_lock_is_owned(self) -> None:
        """somebody who does not hold the lock can neither write through it nor take it"""
        self.contract.acquire()
        self.contract.lock_for_writing("Ayse")

        with pytest.raises(DocumentStateError):
            self.contract.write_as("Bora", "no")
        with pytest.raises(DocumentStateError):
            self.contract.lock_for_writing("Bora")

    def test_using_it_without_acquiring_it_is_refused(self) -> None:
        """reading or writing before acquire is refused, and opens nothing"""
        with pytest.raises(DocumentStateError):
            self.contract.read()
        with pytest.raises(DocumentStateError):
            self.contract.write("x")
        assert StoredDocument.opens_performed == 0

    def test_closing_more_often_than_acquiring_is_harmless(self) -> None:
        """an extra close does nothing"""
        self.contract.acquire()
        by(self.contract.read)
        by(self.contract.close)
        by(self.contract.close)

        assert self.contract.holders == 0
        assert not self.contract.is_open

    def test_the_handle_can_replace_the_document(self) -> None:
        """the handle and the stored document both satisfy Document"""
        opened: list[StoredDocument] = []
        by(lambda: opened.append(StoredDocument("x.txt", "")))

        assert isinstance(self.contract, Document)
        assert isinstance(opened[0], Document)

    def test_the_run(self) -> None:
        """what the vault run prints"""
        assert by(vault.two_holders) == [
            "handle created. opened on disk yet? False",
            "two holders. opened on disk yet? False",
            "  [disk] opened contract.txt",
            "Ayse reads: the original terms",
            "opened on disk now?  True  (opens performed: 1)",
            "",
            "-- locking --",
            "  refused: contract.txt is being edited by Ayse",
            "  now reads: the amended terms",
            "",
            "-- letting go --",
            "Ayse finished. still open? True  (holders: 1)",
            "  [disk] closed contract.txt",
            "Bora finished. still open? False",
            "",
            'close() on the proxy means "I am finished with it", not "close it".',
            "Two holders, two closes, one actual close — and the document was",
            "never opened at all until somebody read from it.",
        ]


# ------------------------------------------------------------------ homework 4: license


class TestLicenseProxy:
    @pytest.fixture(autouse=True)
    def setup(self) -> Iterator[None]:
        VlsiDesigner.reset_launch_count()
        self.server = LicenseServer("VlsiDesigner", 3)
        yield
        VlsiDesigner.reset_launch_count()

    def student(self, name: str) -> LicenseProxy:
        return LicenseProxy(name, self.server)

    def launched(self, *names: str) -> list[LicenseProxy]:
        sessions = [self.student(name) for name in names]
        for session in sessions:
            by(session.launch)
        return sessions

    # protection

    def test_three_seats_serve_three_students_and_refuse_the_fourth(self) -> None:
        """the fourth student is refused, and told where in the queue she stands"""
        self.launched("Ayse", "Bora", "Cem")

        with pytest.raises(NoLicenseAvailableError) as refused:
            self.student("Deniz").launch()

        assert self.server.in_use == 3
        assert self.server.available == 0
        assert refused.value.position == 1
        assert "VlsiDesigner" in str(refused.value)

    def test_the_refusal_is_an_error_not_a_half_working_application(self) -> None:
        """a refused student holds no seat, and cannot open a document"""
        self.launched("Ayse", "Bora", "Cem")
        deniz = self.student("Deniz")

        with pytest.raises(NoLicenseAvailableError):
            deniz.launch()
        assert not deniz.has_license
        with pytest.raises(ApplicationStateError):
            deniz.open("adder.vhd")

    # virtual

    def test_a_refused_student_costs_no_object(self) -> None:
        """three refusals create no application"""
        sessions = self.launched("Ayse", "Bora", "Cem")
        assert VlsiDesigner.launch_count == len(sessions)

        refused = [self.student(name) for name in ("Deniz", "Ece", "Fatma")]
        for session in refused:
            with pytest.raises(NoLicenseAvailableError):
                session.launch()

        assert VlsiDesigner.launch_count == len(sessions)
        assert not [held for session in refused for held in held_by(session)
                    if isinstance(held, VlsiDesigner)]

    def test_relaunching_does_not_pay_for_the_start_up_twice(self) -> None:
        """launch, close and launch again create one application"""
        ayse = self.student("Ayse")

        by(lambda: (ayse.launch(), ayse.close(), ayse.launch()))

        assert VlsiDesigner.launch_count == 1

    # smart reference

    def test_closing_gives_the_seat_to_whoever_waited_longest(self) -> None:
        """closing gives the seat back, and the head of the queue takes it"""
        ayse, _, _ = self.launched("Ayse", "Bora", "Cem")
        for name in ("Deniz", "Ece"):
            with pytest.raises(NoLicenseAvailableError):
                self.student(name).launch()
        assert self.server.queue == ["Deniz", "Ece"]

        by(ayse.close)

        assert self.server.queue == ["Ece"]
        assert self.server.is_holding("Deniz")
        assert not self.server.is_holding("Ayse")
        assert self.server.in_use == 3

    def test_the_promoted_student_can_launch_and_only_then_is_her_application_built(
            self) -> None:
        """the promoted student's application is built when she launches, not before"""
        _, _, ayse = self.launched("Bora", "Cem", "Ayse")
        deniz = self.student("Deniz")
        with pytest.raises(NoLicenseAvailableError):
            deniz.launch()
        assert VlsiDesigner.launch_count == 3

        by(ayse.close)
        assert VlsiDesigner.launch_count == 3
        by(deniz.launch)

        assert VlsiDesigner.launch_count == 4
        assert deniz.open("adder.vhd") == "VlsiDesigner[Deniz] editing adder.vhd"

    def test_asking_twice_does_not_take_two_seats(self) -> None:
        """one student launching twice holds one seat"""
        ayse = self.student("Ayse")

        by(lambda: (ayse.launch(), ayse.launch()))

        assert self.server.in_use == 1
        assert self.server.available == 2

    # the solution

    def test_the_students_code_names_application_and_nothing_about_licenses(
            self) -> None:
        """the student holds an Application, whose members say nothing about a license
        or a seat"""
        app: Application = self.student("Ayse")
        by(app.launch)

        members = get_protocol_members(Application)

        assert app.open("adder.vhd") == "VlsiDesigner[Ayse] editing adder.vhd"
        assert isinstance(app, Application)
        assert members == {"launch", "open", "close"}
        assert not [name for name in members if "license" in name or "seat" in name]

    def test_the_real_application_knows_nothing_about_licenses(self) -> None:
        """VlsiDesigner holds no LicenseServer, and its code does not name one"""
        designer = VlsiDesigner("Ayse")

        assert not [held for held in held_by(designer) if isinstance(held, LicenseServer)]
        assert "LicenseServer" not in tidy_code_of(VlsiDesigner)

    def test_the_run_counts_the_refusals(self) -> None:
        """the run counts the refused students from the sessions it holds"""
        printed = by(license_proxy.three_seats_five_students)

        refusals = [line for line in printed if ": refused — " in line]

        assert len(refusals) == 2
        assert "Two students were refused, and neither cost a single object." in printed

    def test_the_run(self) -> None:
        """what the license run prints"""
        assert by(license_proxy.three_seats_five_students) == [
            "VlsiDesigner: started for Ayse",
            "  Ayse: VlsiDesigner[Ayse] editing adder.vhd",
            "VlsiDesigner: started for Bora",
            "  Bora: VlsiDesigner[Bora] editing adder.vhd",
            "VlsiDesigner: started for Cem",
            "  Cem: VlsiDesigner[Cem] editing adder.vhd",
            "  Deniz: refused — all 3 seats for VlsiDesigner are in use; "
            "Deniz is number 1 in the queue",
            "  Ece: refused — all 3 seats for VlsiDesigner are in use; "
            "Ece is number 2 in the queue",
            "",
            "Seats                    : 3",
            "In use                   : 3",
            "Waiting                  : [Deniz, Ece]",
            "Applications created     : 3",
            "",
            "Ayse closes her session:",
            "VlsiDesigner: closed for Ayse",
            "LicenseProxy: seat released by Ayse — Deniz may now launch",
            "  waiting now             : [Ece]",
            "  Deniz holds a seat?     : True",
            "",
            "VlsiDesigner: started for Deniz",
            "  VlsiDesigner[Deniz] editing multiplier.vhd",
            "",
            "Applications created     : 4",
            "Two students were refused, and neither cost a single object.",
        ]
