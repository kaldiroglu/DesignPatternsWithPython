"""Worked solutions for the three homework problems, and every line their runs print."""

import dataclasses
from datetime import date

import pytest
from printed import by

from dev.kaldiroglu.iterator.hw import bom, business_days, paging
from dev.kaldiroglu.iterator.hw.bom import PartLine, parts_of
from dev.kaldiroglu.iterator.hw.business_days import BusinessDays
from dev.kaldiroglu.iterator.hw.composite import (
    POWDER_COATING,
    Assembly,
    BomLine,
    Part,
    city_bicycle,
)
from dev.kaldiroglu.iterator.hw.paging import PagedIterator


class TestPartsOfABicycle:
    """homework 1: every part of a bill of materials, with quantities multiplied down the tree"""

    def test_spokes_are_multiplied_down_the_tree(self) -> None:
        """two wheels with 36 spokes each give one line of 72 spokes"""
        bike = city_bicycle()
        bike.wheel.change_quantity(bike.spoke, 36)

        spokes = [line for line in parts_of(bike.bicycle) if line.part is bike.spoke]

        assert len(spokes) == 1, "one wheel object used twice gives one spoke line"
        assert spokes[0].quantity == 72
        assert str(spokes[0]) == f"72 x {bike.spoke.name}"

    def test_only_parts_come_out(self) -> None:
        """the walk gives out parts only: assemblies and services are skipped"""
        bike = city_bicycle()
        bike.frame.add(POWDER_COATING)

        names = [line.part.name for line in parts_of(bike.bicycle)]

        assert bike.wheel.name not in names
        assert bike.hub.name not in names
        assert POWDER_COATING.name not in names
        assert bike.spoke.name in names
        assert all(isinstance(line, PartLine) for line in parts_of(bike.bicycle))

    def test_the_walk_ends(self) -> None:
        """the walk raises StopIteration after the last part"""
        parts = parts_of(city_bicycle().hub)
        assert [str(line) for line in parts] == ["1 x Quick-release Axle", "2 x 6001 Sealed Bearing"]

        with pytest.raises(StopIteration):
            next(parts)

    def test_bad_quantities_are_refused(self) -> None:
        """a line needs at least one, and only a line the assembly has can change"""
        with pytest.raises(ValueError, match="quantity must be at least 1, was 0"):
            BomLine(Part("X-1", "Extra"), 0)
        with pytest.raises(ValueError, match="X-1 is not a line of HUB-ASM"):
            city_bicycle().hub.change_quantity(Part("X-1", "Extra"), 3)
        assert isinstance(Assembly("A", "B").add(Part("X-1", "Extra")), Assembly)

    def test_the_run_prints(self) -> None:
        """the hw-bom run lists the ten parts of the bicycle"""
        assert by(bom.parts_of_a_bicycle) == [
            "Parts of a city bicycle, with 36 spokes in each of its two wheels:",
            "  1 x Cromoly Tubeset",
            "  1 x Cromoly Fork",
            "  1 x Paint & Decals",
            "  2 x 700c Rim",
            "  72 x 14g Spoke",
            "  2 x Quick-release Axle",
            "  4 x 6001 Sealed Bearing",
            "  2 x 700x25 Tire",
            "  2 x 700c Inner Tube",
            "  1 x Cromoly Saddle",
            "Assemblies such as the wheel are walked through, not listed.",
        ]


class TestBusinessDays:
    """homework 2: business days, made one at a time and never stored"""

    def test_business_days_skip_weekends_and_holidays(self) -> None:
        """Friday 2026-10-23 to Friday 2026-10-30, with 2026-10-29 a holiday: five days"""
        days = BusinessDays(date(2026, 10, 23), date(2026, 10, 30), frozenset({date(2026, 10, 29)}))

        assert list(days) == [
            date(2026, 10, 23),
            date(2026, 10, 26),
            date(2026, 10, 27),
            date(2026, 10, 28),
            date(2026, 10, 30),
        ]

    def test_no_list_of_dates_is_stored(self) -> None:
        """the object holds two dates and the holidays; the walk makes each day when asked"""
        assert [field.name for field in dataclasses.fields(BusinessDays)] == ["start", "end", "holidays"]

    def test_the_run_prints(self) -> None:
        """the hw-calendar run prints the five days with their weekdays"""
        assert by(business_days.one_week) == [
            "Business days from 2026-10-23 to 2026-10-30, with 2026-10-29 a holiday:",
            "  2026-10-23 FRIDAY",
            "  2026-10-26 MONDAY",
            "  2026-10-27 TUESDAY",
            "  2026-10-28 WEDNESDAY",
            "  2026-10-30 FRIDAY",
        ]


class TestPaging:
    """homework 3: one long sequence, fetched one page at a time"""

    def test_pages_after_the_stop_are_never_fetched(self) -> None:
        """a caller that stops early fetches only the pages up to the one where it stopped"""
        asked: list[int] = []

        def source(number: int) -> list[str]:
            asked.append(number)
            return [f"p{number}a", f"p{number}b"] if number < 5 else []

        results = PagedIterator(source)
        found = next((item for item in results if item == "p1a"), None)

        assert found == "p1a"
        assert results.pages_fetched == 2
        assert asked == [0, 1]

    def test_walking_to_the_end_fetches_every_page(self) -> None:
        """a caller that walks to the end gets every item, and the empty page ends the walk"""
        results = PagedIterator(lambda number: [f"p{number}"] if number < 3 else [])

        assert list(results) == ["p0", "p1", "p2"]
        assert results.pages_fetched == 4, "three pages and the empty one"
        with pytest.raises(StopIteration):
            next(results)
        assert results.pages_fetched == 4, "the end is the end: no page is fetched again"

    def test_the_run_prints(self) -> None:
        """the hw-paging run fetches two of the five pages"""
        assert by(paging.stop_early) == [
            "Looking for p1a in five pages of results:",
            "  fetching page 0",
            "  read p0a",
            "  read p0b",
            "  fetching page 1",
            "  read p1a",
            "Found p1a. Pages fetched: 2 of 5.",
        ]
