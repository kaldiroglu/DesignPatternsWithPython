"""The figures for the sample bicycle, and the money type they are written in.

Both designs, `problem` and `solution`, build their bicycle from these constants. So when the
two designs reach the same totals, the data is the same and only the design differs. There
is no structure here: how the parts nest, and how the nesting is walked, is what the two
designs disagree about.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_CENTS = Decimal("0.01")


@dataclass(frozen=True, order=True, init=False)
class Money:
    """An amount of money, held to two places and rounded half up.

    `Money("24.00")` and `Money(24)` are the same amount, and `Money()` is zero. It adds with
    `+`, repeats with `* quantity`, and prints with a dollar sign: `$396.00`.
    """

    amount: Decimal

    def __init__(self, amount: Decimal | str | int = 0) -> None:
        object.__setattr__(self, "amount",
                           Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP))

    def __add__(self, other: Money) -> Money:
        return Money(self.amount + other.amount)

    def __mul__(self, quantity: int) -> Money:
        return Money(self.amount * quantity)

    __rmul__ = __mul__

    def __str__(self) -> str:
        return f"${self.amount:f}"

    def __format__(self, spec: str) -> str:
        return format(str(self), spec)


@dataclass(frozen=True)
class PartSpec:
    """A purchased part: bought from a supplier and not broken down any further.

    - `part_number`: the catalog identifier
    - `name`: the name a person reads
    - `unit_cost`: the supplier's price for one
    - `weight_grams`: the mass of one, in grams
    """

    part_number: str
    name: str
    unit_cost: Money
    weight_grams: int


@dataclass(frozen=True)
class AssemblySpec:
    """An assembly: something the factory builds from other items.

    - `assembly_cost`: labor, fasteners and paint for this level alone
    - `assembly_weight_grams`: the mass this level adds itself, such as weld
    """

    part_number: str
    name: str
    assembly_cost: Money
    assembly_weight_grams: int


@dataclass(frozen=True)
class ServiceSpec:
    """A subcontracted operation: it costs money, adds no mass, and nobody can put it on a
    shelf. It is the new kind of item both designs are asked to take in.
    """

    part_number: str
    name: str
    fee: Money


# Purchased parts
RIM = PartSpec("RIM-700C", "700c Rim", Money("24.00"), 850)
SPOKE = PartSpec("SPOKE-14G", "14g Spoke", Money("0.40"), 5)
AXLE = PartSpec("AXLE-QR", "Quick-release Axle", Money("6.50"), 120)
BEARING = PartSpec("BEARING-6001", "6001 Sealed Bearing", Money("2.10"), 15)
TIRE = PartSpec("TIRE-700x25", "700x25 Tire", Money("18.00"), 260)
TUBE = PartSpec("TUBE-700", "700c Inner Tube", Money("4.50"), 95)
SADDLE = PartSpec("SADDLE-CR", "Cromoly Saddle", Money("18.00"), 310)
TUBESET = PartSpec("TUBESET-CR", "Cromoly Tubeset", Money("95.00"), 1800)
FORK = PartSpec("FORK-CR", "Cromoly Fork", Money("42.00"), 700)
PAINT = PartSpec("PAINT-KIT", "Paint & Decals", Money("6.00"), 40)

# Assemblies
HUB = AssemblySpec("HUB-ASM", "Wheel Hub", Money("3.00"), 20)
WHEEL = AssemblySpec("WHEEL-ASM", "700c Wheel", Money("12.00"), 0)
FRAME = AssemblySpec("FRAME-ASM", "Frame Assembly", Money("25.00"), 30)
BICYCLE = AssemblySpec("BIKE-CITY", "City Bicycle", Money("40.00"), 0)

# Subcontracted operations
POWDER_COATING = ServiceSpec("SVC-COAT", "Powder Coating", Money("14.00"))

# Quantities
SPOKES_PER_WHEEL = 32
BEARINGS_PER_HUB = 2
WHEELS_PER_BICYCLE = 2

SHIPPING_RATE_PER_KILO = Money("4.90")
"""What shipping costs for each started kilo, in both designs."""
