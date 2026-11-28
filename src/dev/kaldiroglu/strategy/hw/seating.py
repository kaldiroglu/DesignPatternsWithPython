"""Homework 1: seating a booking, under one of three policies."""

from dataclasses import dataclass
from string import ascii_uppercase
from typing import Protocol, Self, runtime_checkable


@dataclass(frozen=True)
class SeatPlan:
    """The cabin: which seats exist, which are free, and what each one is like.

    - `rows`: how many rows
    - `per_row`: seats per row, lettered from A
    - `taken`: seats already given out
    """

    rows: int
    per_row: int
    taken: frozenset[str] = frozenset()

    @property
    def seats(self) -> list[str]:
        """Every seat in the cabin, row by row: 1A, 1B, ... 2A, ..."""
        return [f"{row}{letter}"
                for row in range(1, self.rows + 1)
                for letter in ascii_uppercase[:self.per_row]]

    @property
    def free(self) -> list[str]:
        return [seat for seat in self.seats if seat not in self.taken]

    def is_window(self, seat: str) -> bool:
        """A window seat is the first or last letter in its row."""
        return seat[-1] in ("A", ascii_uppercase[self.per_row - 1])

    @staticmethod
    def row_of(seat: str) -> int:
        return int(seat[:-1])

    def with_taken(self, seats: list[str]) -> Self:
        return type(self)(self.rows, self.per_row, self.taken | frozenset(seats))


@runtime_checkable
class SeatingPolicy(Protocol):
    """The Strategy: how a booking of `party_size` people is seated.

    Three policies are given. The exercise is to write a fourth, and to answer a harder
    question: should the protocol have been about seats at all?
    """

    @property
    def name(self) -> str:
        """The policy's name, for the booking screen."""
        ...

    def allocate(self, plan: SeatPlan, party_size: int) -> list[str]:
        """Seats for one booking, or an empty list when this policy cannot serve it."""
        ...


class FirstAvailable:
    """A ConcreteStrategy: whatever is free, in order. The cheapest fare gets this."""

    name = "FIRST_AVAILABLE"

    def allocate(self, plan: SeatPlan, party_size: int) -> list[str]:
        free = plan.free
        return free[:party_size] if len(free) >= party_size else []


class WindowPreferred:
    """A ConcreteStrategy: windows first, then anything. A frequent flyer gets this."""

    name = "WINDOW_PREFERRED"

    def allocate(self, plan: SeatPlan, party_size: int) -> list[str]:
        free = plan.free
        if len(free) < party_size:
            return []
        windows_first = sorted(free, key=lambda seat: not plan.is_window(seat))
        return windows_first[:party_size]


class KeepTogether:
    """A ConcreteStrategy: the whole party in one row, or nothing.

    This policy shows why the protocol returns a list, and why the list may be empty. This
    algorithm can fail on a cabin where the other two would seat the party, and that is a
    valid answer, not an exception.
    """

    name = "KEEP_TOGETHER"

    def allocate(self, plan: SeatPlan, party_size: int) -> list[str]:
        for row in range(1, plan.rows + 1):
            in_row = [seat for seat in plan.free if plan.row_of(seat) == row]
            if len(in_row) >= party_size:
                return in_row[:party_size]
        return []


@dataclass
class BookingDesk:
    """The Context: holds a policy and seats a booking with it."""

    policy: SeatingPolicy

    def seat(self, plan: SeatPlan, party_size: int) -> list[str]:
        return self.policy.allocate(plan, party_size)


def _listed(seats: list[str]) -> str:
    """A list of seats, printed as [1A, 1B]."""
    return f"[{', '.join(seats)}]"


def seat_a_party() -> None:
    """Seats a party of two under three policies, and shows one policy refusing where another succeeds."""
    cabin = SeatPlan(3, 4)
    desk = BookingDesk(FirstAvailable())

    policies: list[SeatingPolicy] = [FirstAvailable(), WindowPreferred(), KeepTogether()]
    print("An empty cabin of 3 rows, seats A to D, and a party of two:")
    for policy in policies:
        desk.policy = policy
        print(f"  {desk.policy.name}: {_listed(desk.seat(cabin, 2))}")

    scattered = cabin.with_taken(["1A", "1B", "1C", "2A", "2B", "2C", "3A", "3B", "3C", "3D"])
    print(f"Free seats left: {_listed(scattered.free)}")
    print(f"  FIRST_AVAILABLE: {_listed(FirstAvailable().allocate(scattered, 2))}")
    print(f"  KEEP_TOGETHER: {_listed(KeepTogether().allocate(scattered, 2))}"
          " (no row has two free seats)")
