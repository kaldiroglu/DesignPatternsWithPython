"""A small bill of materials, the city bicycle of the Composite course, for homework 1.

Only what the homework needs is here: parts, services and assemblies, and the lines that
join them. Costs, weights and the roll-ups of the Composite example are left out; the
whole example is in `dev.kaldiroglu.composite.bom`.
"""

from dataclasses import dataclass
from typing import Protocol, Self, runtime_checkable


@runtime_checkable
class BomComponent(Protocol):
    """One entry in a bill of materials: a part, a service or an assembly."""

    @property
    def part_number(self) -> str: ...

    @property
    def name(self) -> str: ...

    @property
    def lines(self) -> tuple[BomLine, ...]: ...


@dataclass(frozen=True)
class BomLine:
    """A component, and how many of it the parent assembly needs."""

    component: BomComponent
    quantity: int = 1

    def __post_init__(self) -> None:
        if self.quantity < 1:
            raise ValueError(f"quantity must be at least 1, was {self.quantity}")


@dataclass(frozen=True, eq=False)
class Part:
    """A purchased part that is not broken down any further: a rim, a spoke, a bearing."""

    part_number: str
    name: str

    @property
    def lines(self) -> tuple[BomLine, ...]:
        return ()


@dataclass(frozen=True, eq=False)
class Service:
    """A subcontracted operation, such as powder coating. Nobody can put it on a shelf."""

    part_number: str
    name: str

    @property
    def lines(self) -> tuple[BomLine, ...]:
        return ()


class Assembly:
    """A sub-assembly or a finished product: a list of lines naming what goes into it."""

    def __init__(self, part_number: str, name: str) -> None:
        self.part_number = part_number
        self.name = name
        self._lines: list[BomLine] = []

    def add(self, component: BomComponent, quantity: int = 1) -> Self:
        self._lines.append(BomLine(component, quantity))
        return self

    def change_quantity(self, component: BomComponent, quantity: int) -> None:
        """Gives the line of `component` a new quantity."""
        for index, line in enumerate(self._lines):
            if line.component is component:
                self._lines[index] = BomLine(component, quantity)
                return
        raise ValueError(f"{component.part_number} is not a line of {self.part_number}")

    @property
    def lines(self) -> tuple[BomLine, ...]:
        return tuple(self._lines)


POWDER_COATING = Service("SVC-COAT", "Powder Coating")


@dataclass(frozen=True)
class Bicycle:
    """The bicycle, and the sub-assemblies it is built from.

    `wheel` is one object used twice. `spoke` is here so that a test can change its quantity.
    """

    bicycle: Assembly
    frame: Assembly
    wheel: Assembly
    hub: Assembly
    spoke: Part


def city_bicycle() -> Bicycle:
    """A city bicycle: a frame, two of one wheel, each with a hub inside it, and a saddle."""
    spoke = Part("SPOKE-14G", "14g Spoke")
    hub = (Assembly("HUB-ASM", "Wheel Hub")
           .add(Part("AXLE-QR", "Quick-release Axle"))
           .add(Part("BEARING-6001", "6001 Sealed Bearing"), 2))
    wheel = (Assembly("WHEEL-ASM", "700c Wheel")
             .add(Part("RIM-700C", "700c Rim"))
             .add(spoke, 32)
             .add(hub)
             .add(Part("TIRE-700x25", "700x25 Tire"))
             .add(Part("TUBE-700", "700c Inner Tube")))
    frame = (Assembly("FRAME-ASM", "Frame Assembly")
             .add(Part("TUBESET-CR", "Cromoly Tubeset"))
             .add(Part("FORK-CR", "Cromoly Fork"))
             .add(Part("PAINT-KIT", "Paint & Decals")))
    bicycle = (Assembly("BIKE-CITY", "City Bicycle")
               .add(frame)
               .add(wheel, 2)
               .add(Part("SADDLE-CR", "Cromoly Saddle")))
    return Bicycle(bicycle, frame, wheel, hub, spoke)
