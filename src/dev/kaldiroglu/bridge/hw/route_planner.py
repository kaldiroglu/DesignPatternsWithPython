"""Homework 3, the route planner: three route kinds over two map providers, and then the
company changes provider.

The homework asks for a diff: after the change of provider, what changed on the
abstraction side? A diff cannot be checked by a test, so the tests check what makes an
empty diff possible: no concrete provider class appears in the abstraction's code or type
hints. That catches the leak on the day it is written, not on the day the provider
changes.

The two providers disagree on purpose. The vendor surveyed Uskudar to Levent and found
steps, so `StepFreeRoute` chooses another journey: a different answer, from the same
routing code.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import NamedTuple, Protocol, final, runtime_checkable


@runtime_checkable
class MapProvider(Protocol):
    """The Implementor: what the routing rules may ask of a map. Every member measures one
    leg; none is a routing decision, and none names a vendor."""

    @property
    def name(self) -> str: ...

    def travel_seconds(self, start: str, end: str) -> int: ...

    def toll_minor(self, start: str, end: str) -> int:
        """Tolls in minor units, so there is no rounding."""
        ...

    def step_free(self, start: str, end: str) -> bool: ...


class Leg(NamedTuple):
    """One measured leg of a journey."""

    seconds: int
    toll_minor: int
    step_free: bool


def _leg(legs: dict[tuple[str, str], Leg], start: str, end: str) -> Leg:
    try:
        return legs[start, end]
    except KeyError:
        raise ValueError(f"no leg {start} > {end}") from None


class InHouseMaps:
    """A ConcreteImplementor: the routing engine the company built itself."""

    name = "in-house"
    LEGS = {
        ("Kadikoy", "Levent"): Leg(2400, 1500, False),
        ("Kadikoy", "Uskudar"): Leg(600, 0, True),
        ("Uskudar", "Levent"): Leg(1500, 900, True),
        ("Kadikoy", "Sisli"): Leg(1800, 700, False),
        ("Sisli", "Levent"): Leg(900, 0, True),
    }

    def travel_seconds(self, start: str, end: str) -> int:
        return _leg(self.LEGS, start, end).seconds

    def toll_minor(self, start: str, end: str) -> int:
        return _leg(self.LEGS, start, end).toll_minor

    def step_free(self, start: str, end: str) -> bool:
        return _leg(self.LEGS, start, end).step_free


class VendorMaps:
    """A ConcreteImplementor: the vendor the company changed to. Its numbers disagree with
    the in-house engine's: better traffic data, other toll records, and a closer survey of
    which stations have lifts."""

    name = "vendor"
    LEGS = {
        ("Kadikoy", "Levent"): Leg(2100, 1500, False),
        ("Kadikoy", "Uskudar"): Leg(540, 0, True),
        ("Uskudar", "Levent"): Leg(1080, 900, False),  # the vendor knows about the steps
        ("Kadikoy", "Sisli"): Leg(1500, 700, True),
        ("Sisli", "Levent"): Leg(1020, 0, True),
    }

    def travel_seconds(self, start: str, end: str) -> int:
        return _leg(self.LEGS, start, end).seconds

    def toll_minor(self, start: str, end: str) -> int:
        return _leg(self.LEGS, start, end).toll_minor

    def step_free(self, start: str, end: str) -> bool:
        return _leg(self.LEGS, start, end).step_free


@dataclass(frozen=True)
class Route:
    """One possible journey, already measured."""

    stops: tuple[str, ...]
    seconds: int
    toll_minor: int
    step_free: bool

    def __str__(self) -> str:
        access = "step-free" if self.step_free else "steps"
        return f"{' > '.join(self.stops)}  [{self.seconds}s, {self.toll_minor} toll, {access}]"


class RoutePlanner(ABC):
    """The Abstraction: how to choose between journeys.

    It builds the possible journeys and asks the subclass to score each one; the lowest
    score wins. A score is a tuple, so it compares item by item: the first item decides,
    and the next one breaks a tie.
    """

    def __init__(self, maps: MapProvider) -> None:
        self.maps = maps

    @final
    def plan(self, start: str, end: str, hubs: list[str]) -> Route:
        candidates = [self._measure((start, end))]
        candidates += [self._measure((start, hub, end)) for hub in hubs]
        return min(candidates, key=self._score)

    @abstractmethod
    def _score(self, route: Route) -> tuple[int, ...]:
        """Lower is better."""

    def _measure(self, stops: tuple[str, ...]) -> Route:
        legs = list(zip(stops, stops[1:]))
        return Route(stops,
                     sum(self.maps.travel_seconds(a, b) for a, b in legs),
                     sum(self.maps.toll_minor(a, b) for a, b in legs),
                     all(self.maps.step_free(a, b) for a, b in legs))


class FastestRoute(RoutePlanner):
    """A RefinedAbstraction: only time matters."""

    def _score(self, route: Route) -> tuple[int, ...]:
        return (route.seconds,)


class CheapestRoute(RoutePlanner):
    """A RefinedAbstraction: tolls first, and time only to break a tie."""

    def _score(self, route: Route) -> tuple[int, ...]:
        return (route.toll_minor, route.seconds)


class StepFreeRoute(RoutePlanner):
    """A RefinedAbstraction: the fastest of the journeys a wheelchair can make.

    A journey with steps is not removed: it scores behind every step-free one. So if every
    journey has steps, the planner still returns the best of them instead of raising an
    error. That is a decision of the abstraction, and no map provider takes part in it.
    """

    def _score(self, route: Route) -> tuple[int, ...]:
        return (not route.step_free, route.seconds)


HUBS = ["Uskudar", "Sisli"]


def change_provider() -> None:
    """Three route kinds over two map providers, from the same routing code."""
    providers: list[MapProvider] = [InHouseMaps(), VendorMaps()]
    for maps in providers:
        print(f"--- {maps.name} ---")
        print(f"  fastest    {FastestRoute(maps).plan('Kadikoy', 'Levent', HUBS)}")
        print(f"  cheapest   {CheapestRoute(maps).plan('Kadikoy', 'Levent', HUBS)}")
        print(f"  step-free  {StepFreeRoute(maps).plan('Kadikoy', 'Levent', HUBS)}")
    print()
    print("Different answers, identical routing code. The only line that changed")
    print("between the two blocks above is the one that chose a provider.")
