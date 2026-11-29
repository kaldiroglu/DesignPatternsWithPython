"""GoF Sample Code (pp. 170–172): computer equipment put together into larger units.

| GoF role  | Class                                                  |
|-----------|--------------------------------------------------------|
| Component | `Equipment`                                            |
| Leaf      | `FloppyDisk`, `Card`                                   |
| Composite | `CompositeEquipment`; `Chassis`, `Cabinet`, `Bus` in `pc` |
| Client    | `pc.assemble_a_pc`, GoF's assembly code from p. 172    |

A bus holds cards, a chassis holds buses and drives, and a cabinet holds a chassis. A price
or power question has the same call for one card and for a whole cabinet.

`Equipment` declares `add` and `remove`, as GoF's class does (p. 170): the transparent side
of GoF implementation issue 4 (declaring the child management operations), p. 167. GoF's
`CreateIterator` is `__iter__` here: every piece of equipment can be walked, and a leaf
gives nothing, as GoF's `NullIterator` "iterates over the empty set" (p. 170).
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_CENTS = Decimal("0.01")


@dataclass(frozen=True, order=True, init=False)
class Currency:
    """An amount of money, held to two places and rounded half up, so that a price is never
    a float. It supports the example; it is not part of the pattern."""

    amount: Decimal

    def __init__(self, amount: Decimal | str | int = 0) -> None:
        object.__setattr__(self, "amount",
                           Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP))

    def __add__(self, other: Currency) -> Currency:
        return Currency(self.amount + other.amount)

    def __mul__(self, factor: Decimal) -> Currency:
        """This amount times `factor`, such as the share left after a discount."""
        return Currency(self.amount * factor)

    def __str__(self) -> str:
        return f"${self.amount:f}"


class Equipment(ABC):
    """The Component: GoF's `Equipment` class (p. 170)."""

    def __init__(self, name: str) -> None:
        self.name = name

    @property
    @abstractmethod
    def power(self) -> int:
        """Power use in watts."""

    @property
    @abstractmethod
    def net_price(self) -> Currency:
        """The list price."""

    @property
    @abstractmethod
    def discount_price(self) -> Currency:
        """The price charged, after the discount."""

    # Child management, declared on the Component.

    def add(self, part: Equipment) -> None:
        """Raises `TypeError`: a simple piece of equipment is not an assembly.
        `CompositeEquipment` overrides it."""
        raise TypeError(f"{self.name} is not an assembly and cannot contain other equipment")

    def remove(self, part: Equipment) -> None:
        raise TypeError(f"{self.name} is not an assembly and cannot contain other equipment")

    def __iter__(self) -> Iterator[Equipment]:
        """The equipment inside: nothing for a simple piece, so a client walks any piece
        without asking what kind it is."""
        return iter(())

    @property
    def is_composite(self) -> bool:
        return False


class FloppyDisk(Equipment):
    """A Leaf: a disk drive answers from its own figures."""

    DISCOUNT_RATE = Decimal("0.10")

    def __init__(self, name: str, watts: int = 15, list_price: Currency = Currency(35)) -> None:
        super().__init__(name)
        self._watts = watts
        self._list_price = list_price

    @property
    def power(self) -> int:
        return self._watts

    @property
    def net_price(self) -> Currency:
        return self._list_price

    @property
    def discount_price(self) -> Currency:
        return self._list_price * (1 - self.DISCOUNT_RATE)


class Card(Equipment):
    """A Leaf: an expansion card that goes into a `Bus`."""

    DISCOUNT_RATE = Decimal("0.05")

    def __init__(self, name: str, watts: int = 8, list_price: Currency = Currency(120)) -> None:
        super().__init__(name)
        self._watts = watts
        self._list_price = list_price

    @property
    def power(self) -> int:
        return self._watts

    @property
    def net_price(self) -> Currency:
        return self._list_price

    @property
    def discount_price(self) -> Currency:
        return self._list_price * (1 - self.DISCOUNT_RATE)


class CompositeEquipment(Equipment):
    """The Composite: GoF's `CompositeEquipment` (p. 171), the base class for equipment
    that holds other equipment.

    Each roll-up is the assembly's own share plus the answers of its parts. A part may be a
    card or a whole chassis; the sum ends by itself when it reaches the leaves. A subclass
    gives its own share through `own_power`, `own_net_price` and `own_discount_rate`, so the
    sum is written in this class only.
    """

    def __init__(self, name: str) -> None:
        super().__init__(name)
        self._equipment: list[Equipment] = []

    @property
    def own_power(self) -> int:
        """The power the assembly itself uses, without its parts: 0 unless a subclass says."""
        return 0

    @property
    def own_net_price(self) -> Currency:
        """The price of the assembly itself, without its parts."""
        return Currency()

    @property
    def own_discount_rate(self) -> Decimal:
        """The discount on the assembly itself."""
        return Decimal(0)

    @property
    def power(self) -> int:
        return self.own_power + sum(part.power for part in self._equipment)

    @property
    def net_price(self) -> Currency:
        return sum((part.net_price for part in self._equipment), self.own_net_price)

    @property
    def discount_price(self) -> Currency:
        own = self.own_net_price * (1 - self.own_discount_rate)
        return sum((part.discount_price for part in self._equipment), own)

    def add(self, part: Equipment) -> None:
        self._equipment.append(part)

    def remove(self, part: Equipment) -> None:
        self._equipment.remove(part)

    def __iter__(self) -> Iterator[Equipment]:
        return iter(tuple(self._equipment))

    def __len__(self) -> int:
        return len(self._equipment)

    @property
    def is_composite(self) -> bool:
        return True

    @property
    def parts(self) -> tuple[Equipment, ...]:
        """The equipment held directly."""
        return tuple(self._equipment)
