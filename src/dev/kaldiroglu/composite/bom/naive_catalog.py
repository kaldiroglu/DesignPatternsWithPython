"""The sample bicycle built without the pattern, and the runs that show what the design costs.

The wheel is built twice, because `problem.Assembly` has no place for a quantity, so the
bicycle hands out two wheels and two hubs.
"""

from dataclasses import dataclass

from dev.kaldiroglu.composite.bom import domain
from dev.kaldiroglu.composite.bom.problem import (
    WALKS,
    Assembly,
    Part,
    Service,
    list_entries,
    naive_part_count,
    naive_total_cost,
    naive_total_weight_grams,
)
from dev.kaldiroglu.composite.bom.product_catalog import city_bicycle, lines_walked


@dataclass(frozen=True)
class NaiveBicycle:
    """The bicycle, and the objects inside it that the tests reach.

    It must hand out two wheels and two hubs, where the Composite bicycle hands out one of
    each. The design forces the copy.
    """

    bicycle: Assembly
    frame: Assembly
    wheel1: Assembly
    wheel2: Assembly
    hub1: Assembly
    hub2: Assembly


def _wheel() -> Assembly:
    """Builds one wheel, with its hub. It is called once for each wheel on the bicycle."""
    hub = Assembly.from_spec(domain.HUB)
    hub.add_part(Part.from_spec(domain.AXLE))
    hub.add_part(Part.from_spec(domain.BEARING), domain.BEARINGS_PER_HUB)

    wheel = Assembly.from_spec(domain.WHEEL)
    wheel.add_part(Part.from_spec(domain.RIM))
    wheel.add_part(Part.from_spec(domain.SPOKE), domain.SPOKES_PER_WHEEL)  # 32 entries
    wheel.add_sub_assembly(hub)
    wheel.add_part(Part.from_spec(domain.TIRE))
    wheel.add_part(Part.from_spec(domain.TUBE))
    return wheel


def naive_city_bicycle() -> NaiveBicycle:
    """The sample bicycle in this design: a frame, two wheels built separately, a saddle."""
    frame = Assembly.from_spec(domain.FRAME)
    frame.add_part(Part.from_spec(domain.TUBESET))
    frame.add_part(Part.from_spec(domain.FORK))
    frame.add_part(Part.from_spec(domain.PAINT))

    # A quantity cannot be written down, so the wheel is built twice: two objects equal in
    # every field, and the same in no way the code can rely on.
    wheel1 = _wheel()
    wheel2 = _wheel()

    bicycle = Assembly.from_spec(domain.BICYCLE)
    bicycle.add_sub_assembly(frame)
    bicycle.add_sub_assembly(wheel1)
    bicycle.add_sub_assembly(wheel2)
    bicycle.add_part(Part.from_spec(domain.SADDLE))
    return NaiveBicycle(bicycle, frame, wheel1, wheel2,
                        wheel1.sub_assemblies[0], wheel2.sub_assemblies[0])


def right_answers() -> None:
    """The naive totals: they are right."""
    bicycle = naive_city_bicycle().bicycle
    print("=== The naive design gets the right answers ===")
    print(f"Bicycle cost:   {naive_total_cost(bicycle)}")
    print(f"Bicycle weight: {naive_total_weight_grams(bicycle)} g")
    print(f"Bicycle parts:  {naive_part_count(bicycle)}")


def repeated_walks() -> None:
    """The three copies of the same walk, by name."""
    print("=== ...but every client re-implements the same walk ===")
    width = max(len(walk.__name__) for walk in WALKS)
    for number, walk in enumerate(WALKS, start=1):
        print(f"{walk.__name__:<{width}} — walk #{number}")
    print("Each one branches on isinstance and iterates BOTH child lists.")


def list_entries_walked() -> None:
    """85 list entries walked, where the Composite walks 13."""
    print("=== ...and pays for every duplicated list entry ===")
    print(f"Child-list entries walked per query: {list_entries(naive_city_bicycle().bicycle)}")
    print(f"(the Composite version walks {lines_walked(city_bicycle().bicycle)})")


def wheel_drift() -> None:
    """One wheel stored twice: $397.60 instead of $399.20."""
    catalog = naive_city_bicycle()
    print("=== ...and cannot share a sub-assembly ===")
    print(f"Are the two wheels the same object? {catalog.wheel1 is catalog.wheel2}")
    print(f"Wheel 1 costs {naive_total_cost(catalog.wheel1)}, "
          f"wheel 2 costs {naive_total_cost(catalog.wheel2)}")

    # The change made the way a developer would make it: to "the wheel", of which there are
    # two without anyone saying so.
    catalog.wheel1.add_part(Part.from_spec(domain.SPOKE), 4)  # 32 -> 36 spokes
    print("Engineering change: 4 more spokes on the wheel...")
    print(f"Wheel 1 now costs {naive_total_cost(catalog.wheel1)}, "
          f"wheel 2 still costs {naive_total_cost(catalog.wheel2)}")

    right = city_bicycle()
    right.wheel.change_quantity(right.spoke, domain.SPOKES_PER_WHEEL + 4)
    print("The two wheels have silently drifted apart, and the bicycle now costs "
          f"{naive_total_cost(catalog.bicycle)} instead of the {right.bicycle.total_cost} "
          "it should.")


def new_item() -> None:
    """A new kind of item, and the walks raise ValueError."""
    print("=== ...and breaks when a new kind of item arrives ===")
    coating = Service.from_spec(domain.POWDER_COATING)
    try:
        naive_total_cost(coating)
    except ValueError as error:
        print(f"Adding a subcontracted operation: {error}")
    print("Every one of the three walks needs a new isinstance branch, "
          "and Assembly needs a third collection.")
