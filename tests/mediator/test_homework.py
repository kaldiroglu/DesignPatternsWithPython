"""The three homework solutions: a bank queue, a control tower and a booking form."""

import datetime

import pytest
from printed import by, held_by, tidy_code_of

from dev.kaldiroglu.mediator.hw import air_traffic, bank_queue, booking_form
from dev.kaldiroglu.mediator.hw.air_traffic import Aircraft, ControlTower
from dev.kaldiroglu.mediator.hw.bank_queue import Customer, QueueManager, Teller
from dev.kaldiroglu.mediator.hw.booking_form import BookingForm

# Homework 1: the queue manager pairs customers and tellers in arrival order.


def test_pairs_in_arrival_order() -> None:
    """customers take numbers, and free tellers call them in arrival order"""
    manager = QueueManager()
    teller_one = Teller("Teller 1", manager)
    teller_two = Teller("Teller 2", manager)

    Customer("Elif", manager).arrive()
    Customer("Burak", manager).arrive()
    teller_two.free()
    teller_one.free()
    teller_one.free()
    Customer("Mert", manager).arrive()

    assert manager.log == (
        "Elif takes number 1",
        "Burak takes number 2",
        "Teller 2 calls number 1 (Elif)",
        "Teller 1 calls number 2 (Burak)",
        "Teller 1 waits for a customer",
        "Mert takes number 3",
        "Teller 1 calls number 3 (Mert)",
    )


def test_no_colleague_knows_another() -> None:
    """customers and tellers never refer to each other; each holds the manager"""
    manager = QueueManager()
    teller = Teller("Teller 1", manager)
    customer = Customer("Elif", manager)
    teller.free()
    customer.arrive()

    assert not any(isinstance(held, Teller) for held in held_by(customer))
    assert not any(isinstance(held, Customer) for held in held_by(teller))
    assert manager in held_by(customer)
    assert manager in held_by(teller)


def test_bank_queue_output() -> None:
    """the bank-queue run prints the manager's log"""
    assert by(bank_queue.two_tellers) == [
        "Teller 1 waits for a customer",
        "Ayse takes number 1",
        "Teller 1 calls number 1 (Ayse)",
        "Mert takes number 2",
        "Deniz takes number 3",
        "Teller 2 calls number 2 (Mert)",
        "Teller 1 calls number 3 (Deniz)",
    ]


# Homework 2: the control tower gives the runway to one aircraft at a time.


def test_one_at_a_time() -> None:
    """one aircraft on the runway at a time; the next one waiting gets it when it is clear"""
    tower = ControlTower()
    tk1 = Aircraft("TK1", "land", tower)
    pc2 = Aircraft("PC2", "take off", tower)
    lh3 = Aircraft("LH3", "land", tower)

    tk1.request()
    pc2.request()
    lh3.request()
    tk1.clear()
    pc2.clear()

    assert tower.log == (
        "TK1 may land",
        "PC2 waits",
        "LH3 waits",
        "TK1 clears the runway",
        "PC2 may take off",
        "PC2 clears the runway",
        "LH3 may land",
    )
    with pytest.raises(RuntimeError, match="TK1 is not on the runway"):
        tk1.clear()


def test_every_method_holds_the_lock() -> None:
    """every public member of the tower does its work while it holds the lock"""
    public = {name: member for name, member in vars(ControlTower).items()
              if not name.startswith("_")}

    assert sorted(public) == ["log", "request", "runway_clear"]
    for name, member in public.items():
        code = member.fget if isinstance(member, property) else member
        assert "with self._lock:" in tidy_code_of(code), name


def test_air_traffic_output() -> None:
    """the air-traffic run prints the tower's log"""
    assert by(air_traffic.three_aircraft) == [
        "TK1 may land",
        "PC2 waits",
        "AJ3 waits",
        "TK1 clears the runway",
        "PC2 may land",
        "PC2 clears the runway",
        "AJ3 may take off",
    ]


# Homework 3: the booking form decides, in one method, whether Book is enabled.


def test_book_needs_all_three() -> None:
    """Book is enabled only when a room and a date are chosen and the people fit"""
    form = BookingForm()
    form.room = "Small"
    assert not form.book_enabled
    form.date = datetime.date(2026, 10, 12)
    assert not form.book_enabled, "no attendees yet"
    form.attendees = 4
    assert form.book_enabled

    form.click_book()
    assert form.booked == ("Small on 2026-10-12 for 4",)


def test_the_room_is_too_small() -> None:
    """too many people for the room disables Book and warns, and a larger room fixes both"""
    form = BookingForm()
    form.date = datetime.date(2026, 10, 12)
    form.attendees = 6
    form.room = "Small"

    assert not form.book_enabled
    assert form.warning == "Small holds 4 people"
    form.click_book()
    assert form.booked == ()

    form.room = "Large"
    assert form.book_enabled
    assert form.warning == ""


def test_booking_form_output() -> None:
    """the booking-form run prints Book and the warning for each room, then the booking"""
    assert by(booking_form.six_people) == [
        "Small room: Book enabled False, warning 'Small holds 4 people'",
        "Large room: Book enabled True, warning ''",
        "Booked: [Large on 2026-10-12 for 6]",
    ]
