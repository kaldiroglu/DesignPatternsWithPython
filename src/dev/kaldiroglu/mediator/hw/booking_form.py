"""Homework 3: a meeting-room booking form, with the form itself as the Mediator.

Three fields depend on each other: the room has a capacity, the number of attendees must
fit in it, and Book is enabled only when a room and a date are chosen and the people fit.
Setting a field reports a change; the form decides what follows, in `_changed`. No field
knows another.
"""

import datetime

CAPACITY = {"Small": 4, "Large": 12}
"""How many people each room holds."""


class BookingForm:
    """The Mediator: every rule of the form is in `_changed`."""

    def __init__(self) -> None:
        self._room = ""
        self._date: datetime.date | None = None
        self._attendees = 0
        self._book_enabled = False
        self._warning = ""
        self._booked: list[str] = []

    @property
    def room(self) -> str:
        return self._room

    @room.setter
    def room(self, room: str) -> None:
        self._room = room
        self._changed()

    @property
    def date(self) -> datetime.date | None:
        return self._date

    @date.setter
    def date(self, day: datetime.date) -> None:
        self._date = day
        self._changed()

    @property
    def attendees(self) -> int:
        return self._attendees

    @attendees.setter
    def attendees(self, attendees: int) -> None:
        self._attendees = attendees
        self._changed()

    def click_book(self) -> None:
        if self._book_enabled:
            self._booked.append(f"{self._room} on {self._date} for {self._attendees}")

    def _changed(self) -> None:
        """Every rule of the form, in one place."""
        capacity = CAPACITY.get(self._room, 0)
        fits = 0 < self._attendees <= capacity
        too_many = bool(self._room) and self._attendees > capacity
        self._warning = f"{self._room} holds {capacity} people" if too_many else ""
        self._book_enabled = bool(self._room) and self._date is not None and fits

    @property
    def book_enabled(self) -> bool:
        return self._book_enabled

    @property
    def warning(self) -> str:
        return self._warning

    @property
    def booked(self) -> tuple[str, ...]:
        return tuple(self._booked)


def six_people() -> None:
    """Books a room for six: the small room disables Book and warns; the large one fits."""
    form = BookingForm()
    form.room = "Small"
    form.date = datetime.date(2026, 10, 12)
    form.attendees = 6
    print(f"Small room: Book enabled {form.book_enabled}, warning '{form.warning}'")

    form.room = "Large"
    print(f"Large room: Book enabled {form.book_enabled}, warning '{form.warning}'")

    form.click_book()
    print(f"Booked: [{', '.join(form.booked)}]")
