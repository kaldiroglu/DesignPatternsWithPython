"""GoF Sample Code (p. 172): the three composites of the PC, and GoF's code that puts it
together. The Component, the two leaves and `CompositeEquipment` are in `equipment`.
"""

from collections.abc import Iterator
from decimal import Decimal

from dev.kaldiroglu.composite.gof.equipment import (
    Card,
    CompositeEquipment,
    Currency,
    Equipment,
    FloppyDisk,
)


class Chassis(CompositeEquipment):
    """A Composite (p. 172) that holds buses and drives. GoF's `Chassis::NetPrice` adds the
    chassis's own price to the sum; here the chassis gives its own share and the sum stays in
    `CompositeEquipment`."""

    def __init__(self, name: str, watts: int = 25, list_price: Currency = Currency(210)) -> None:
        super().__init__(name)
        self._watts = watts
        self._list_price = list_price

    @property
    def own_power(self) -> int:
        return self._watts

    @property
    def own_net_price(self) -> Currency:
        return self._list_price

    @property
    def own_discount_rate(self) -> Decimal:
        return Decimal("0.15")


class Cabinet(CompositeEquipment):
    """A Composite (p. 172) that holds a chassis. It uses no power itself: a composite need
    not add anything to the sum, and its whole job can be to hold children."""

    def __init__(self, name: str, list_price: Currency = Currency(90)) -> None:
        super().__init__(name)
        self._list_price = list_price

    @property
    def own_net_price(self) -> Currency:
        return self._list_price

    @property
    def own_discount_rate(self) -> Decimal:
        return Decimal("0.20")


class Bus(CompositeEquipment):
    """A Composite (p. 172) that holds cards, and is held by a `Chassis`. Being a composite
    is a role an object plays: the bus is a child of the chassis and a parent of the card."""

    def __init__(self, name: str, watts: int = 10, list_price: Currency = Currency(75)) -> None:
        super().__init__(name)
        self._watts = watts
        self._list_price = list_price

    @property
    def own_power(self) -> int:
        return self._watts

    @property
    def own_net_price(self) -> Currency:
        return self._list_price

    @property
    def own_discount_rate(self) -> Decimal:
        return Decimal("0.10")


def assemble_the_pc() -> tuple[Cabinet, Chassis]:
    """GoF's assembly code (p. 172), line for line."""
    cabinet = Cabinet("PC Cabinet")
    chassis = Chassis("PC Chassis")
    cabinet.add(chassis)
    bus = Bus("MCA Bus")
    bus.add(Card("16Mbs Token Ring"))
    chassis.add(bus)
    chassis.add(FloppyDisk("3.5in Floppy"))
    return cabinet, chassis


def _tree_lines(equipment: Equipment, indent: str = "") -> Iterator[str]:
    """Walks any equipment tree with no type test: a leaf gives an empty iteration."""
    yield f"{indent}{equipment.name} (net {equipment.net_price}, {equipment.power} W)"
    for part in equipment:
        yield from _tree_lines(part, indent + "    ")


def assemble_a_pc() -> None:
    """GoF's PC: the tree, the roll-ups, and the same calls on one leaf."""
    cabinet, chassis = assemble_the_pc()
    print("--- The assembled equipment ---")
    for line in _tree_lines(cabinet):
        print(line)

    print()
    print("--- One call, answered by the whole subtree ---")
    print(f"The net price of the chassis is {chassis.net_price}")
    print(f"The net price of the cabinet is {cabinet.net_price}")
    print(f"The cabinet draws {cabinet.power} W")
    print(f"The cabinet's discount price is {cabinet.discount_price}")

    print()
    print("--- The same calls work on a single leaf ---")
    lone: Equipment = Card("Ethernet")
    print(f"{lone.name}: net {lone.net_price}, discount {lone.discount_price}, {lone.power} W")
