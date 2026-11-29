"""The sample bicycle built as a Composite, two clients of it, and the runs.

The bicycle is built from the same figures in `domain` as the bicycle in `problem`. The
naive design builds the wheel twice and hands out two wheels and two hubs; this one builds
the wheel once and says `.add(wheel, 2)`.

`shipping_estimate` and `lines_walked` are clients written for `BomComponent` alone. Each
works for a whole bicycle and for one spoke, and neither tests a type.
"""

from dataclasses import dataclass

from dev.kaldiroglu.composite.bom import domain
from dev.kaldiroglu.composite.bom.domain import SHIPPING_RATE_PER_KILO, Money
from dev.kaldiroglu.composite.bom.assembly import Assembly
from dev.kaldiroglu.composite.bom.solution import BomComponent, Part, Service


@dataclass(frozen=True)
class Bicycle:
    """The bicycle, and the sub-assemblies it is built from.

    `wheel` is one object, used twice. `hub` is inside the wheel. `spoke` is here so that a
    run or a test can change its quantity.
    """

    bicycle: Assembly
    frame: Assembly
    wheel: Assembly
    hub: Assembly
    spoke: Part


def city_bicycle() -> Bicycle:
    """A city bicycle, four levels deep: a frame, two of one wheel with a hub inside it,
    and a saddle bought as one part."""
    spoke = Part.from_spec(domain.SPOKE)
    hub = (Assembly.from_spec(domain.HUB)
           .add(Part.from_spec(domain.AXLE))
           .add(Part.from_spec(domain.BEARING), domain.BEARINGS_PER_HUB))
    wheel = (Assembly.from_spec(domain.WHEEL)
             .add(Part.from_spec(domain.RIM))
             .add(spoke, domain.SPOKES_PER_WHEEL)  # one part, one line, quantity 32
             .add(hub)  # an assembly inside an assembly
             .add(Part.from_spec(domain.TIRE))
             .add(Part.from_spec(domain.TUBE)))
    frame = (Assembly.from_spec(domain.FRAME)
             .add(Part.from_spec(domain.TUBESET))
             .add(Part.from_spec(domain.FORK))
             .add(Part.from_spec(domain.PAINT)))
    bicycle = (Assembly.from_spec(domain.BICYCLE)
               .add(frame)
               .add(wheel, domain.WHEELS_PER_BICYCLE)  # one wheel object, needed twice
               .add(Part.from_spec(domain.SADDLE)))
    return Bicycle(bicycle, frame, wheel, hub, spoke)


def shipping_estimate(component: BomComponent) -> Money:
    """What it costs to ship any component, for each started kilo."""
    kilos = max(1, (component.total_weight_grams + 999) // 1000)
    return SHIPPING_RATE_PER_KILO * kilos


def lines_walked(component: BomComponent) -> int:
    """How many lines a walk of the whole component visits. A shared wheel's lines are
    visited once, because the wheel is on one line with a quantity of 2."""
    return sum(1 + lines_walked(line.component) for line in component)


def _after_the_engineering_change() -> Bicycle:
    """The bicycle with 36 spokes on each wheel instead of 32."""
    catalog = city_bicycle()
    catalog.wheel.change_quantity(catalog.spoke, 36)
    return catalog


def product_structure() -> None:
    """The product structure as a tree, from one call."""
    print("=== The product structure ===")
    print(city_bicycle().bicycle.to_tree())


def _report(component: BomComponent) -> None:
    """Prints the three roll-ups of any component."""
    kind = "(assembly)" if component.is_assembly else "(purchased part)"
    print(f"{component.name:<22} {kind:<18} cost {component.total_cost:>9}   "
          f"{component.total_weight_grams:6d} g   {component.part_count:3d} part(s)")


def roll_ups() -> None:
    """The same three questions at four levels, one call each."""
    catalog = city_bicycle()
    print("=== Roll-ups: one call each, at any level ===")
    for component in (catalog.bicycle, catalog.wheel, catalog.hub, catalog.spoke):
        _report(component)  # a part answers the same three questions


def sharing() -> None:
    """Two wheels, one object: the quantity is on the line."""
    catalog = city_bicycle()
    print("=== Sharing: two wheels, one object ===")
    line = catalog.bicycle.lines[1]
    print(f"Line 2 of the bicycle requires {line.quantity} x {line.component.name}")
    print(f"Is it the same object as the catalog's wheel? {line.component is catalog.wheel}")


def engineering_change() -> None:
    """36 spokes per wheel, and every total above it follows."""
    catalog = city_bicycle()
    bicycle = catalog.bicycle
    print("=== An engineering change deep in the tree ===")
    print(f"Before: bicycle costs {bicycle.total_cost} and weighs {bicycle.total_weight_grams} g")
    catalog.wheel.change_quantity(catalog.spoke, 36)  # 32 -> 36 spokes on each wheel
    print("Change: 36 spokes per wheel instead of 32")
    print(f"After:  bicycle costs {bicycle.total_cost} and weighs {bicycle.total_weight_grams} g")
    print("Both wheels changed, and the roll-up above them was recomputed automatically.")


def shipping_for_any_component() -> None:
    """One client, for a bicycle and for a spoke."""
    catalog = _after_the_engineering_change()
    print("=== A client that does not know or care about the type ===")
    print(f"Shipping estimate for the bicycle: {shipping_estimate(catalog.bicycle)}")
    print(f"Shipping estimate for a single spoke: {shipping_estimate(catalog.spoke)}")


def new_item() -> None:
    """A new kind of item: one new class, and no client edited."""
    catalog = _after_the_engineering_change()
    bicycle = catalog.bicycle
    print("=== A new kind of item costs one class and no client edits ===")
    coating = Service.from_spec(domain.POWDER_COATING)
    cost_before = bicycle.total_cost
    catalog.frame.add(coating)
    print(f"Added {coating.name} ({coating.total_cost}) to the frame.")
    print(f"Bicycle cost {cost_before} -> {bicycle.total_cost}, "
          f"weight unchanged at {bicycle.total_weight_grams} g, "
          f"part count unchanged at {bicycle.part_count}.")
    print("The tree printer and shipping_estimate were never told this class exists:")
    print(f"Shipping estimate is still {shipping_estimate(bicycle)}.")


def acyclic() -> None:
    """A wheel that would hold the whole bicycle is refused."""
    catalog = city_bicycle()
    print("=== The structure is kept acyclic ===")
    try:
        catalog.wheel.add(catalog.bicycle)  # a wheel that holds the whole bicycle
    except ValueError as error:
        print(f"Rejected as expected: {error}")
