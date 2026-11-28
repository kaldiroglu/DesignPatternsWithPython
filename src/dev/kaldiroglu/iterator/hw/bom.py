"""Homework 1: every part in a bill of materials, with the quantity the whole product needs.

`parts_of` is a generator. It walks the tree depth first and gives out only parts:
assemblies are containers, and services have nothing to pick from a shelf. The quantity is
multiplied along the path from the top: two wheels, each with thirty-six spokes, give one
line of seventy-two spokes.

The homework question was whether a part used in two places should come out twice. Here
it does: one `PartLine` for each place it is used. A purchasing report that wants one line
per part number adds them up afterwards. Both answers are defensible; the point is to
choose one and say so.
"""

from collections.abc import Iterator
from dataclasses import dataclass

from dev.kaldiroglu.iterator.hw.composite import BomComponent, Part, city_bicycle


@dataclass(frozen=True)
class PartLine:
    """One part, and how many of it the whole product needs."""

    part: Part
    quantity: int

    def __str__(self) -> str:
        return f"{self.quantity} x {self.part.name}"


def parts_of(component: BomComponent, quantity: int = 1) -> Iterator[PartLine]:
    """Every part below `component`, depth first, with its quantity multiplied down the tree."""
    if isinstance(component, Part):
        yield PartLine(component, quantity)
    for line in component.lines:
        yield from parts_of(line.component, quantity * line.quantity)


def parts_of_a_bicycle() -> None:
    """Lists a city bicycle's parts only, with quantities multiplied down the tree."""
    bike = city_bicycle()
    bike.wheel.change_quantity(bike.spoke, 36)

    print("Parts of a city bicycle, with 36 spokes in each of its two wheels:")
    for line in parts_of(bike.bicycle):
        print(f"  {line}")
    print("Assemblies such as the wheel are walked through, not listed.")
