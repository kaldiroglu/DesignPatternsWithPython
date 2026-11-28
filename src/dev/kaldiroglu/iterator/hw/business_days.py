"""Homework 2: the business days between two dates.

There is no collection behind this walk. `BusinessDays` holds two dates and the holidays,
and its generator computes the next day when asked, skipping weekends and holidays. A year
of business days is never stored. This is the point of the exercise: an iterator hides how
elements are produced, and "stored in a list" is only one way.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, timedelta

SATURDAY = 5  # date.weekday(): Monday is 0, Sunday is 6


@dataclass(frozen=True)
class BusinessDays:
    """Every business day from `start` up to and including `end`."""

    start: date
    end: date
    holidays: frozenset[date] = frozenset()

    def __iter__(self) -> Iterator[date]:
        day = self.start
        while day <= self.end:
            if day.weekday() < SATURDAY and day not in self.holidays:
                yield day
            day += timedelta(days=1)


def one_week() -> None:
    """The business days of one week, skipping the weekend and a holiday, without a list of dates."""
    holiday = date(2026, 10, 29)
    days = BusinessDays(date(2026, 10, 23), date(2026, 10, 30), frozenset({holiday}))

    print(f"Business days from 2026-10-23 to 2026-10-30, with {holiday} a holiday:")
    for day in days:
        print(f"  {day} {day.strftime('%A').upper()}")
