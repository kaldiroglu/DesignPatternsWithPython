"""The types every carrier prices: money, shipments and quotes."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_CENTS = Decimal("0.01")


@dataclass(frozen=True, order=True, init=False)
class Money:
    """An amount, held to two places and rounded half up, so the examples never disagree."""

    amount: Decimal

    def __init__(self, amount: Decimal | str | int = 0) -> None:
        object.__setattr__(self, "amount",
                           Decimal(amount).quantize(_CENTS, rounding=ROUND_HALF_UP))

    def __add__(self, other: Money) -> Money:
        return Money(self.amount + other.amount)

    def __mul__(self, units: int) -> Money:
        return Money(self.amount * units)

    __rmul__ = __mul__

    def percent_more(self, percent: int) -> Money:
        """Adds a percentage, so `percent_more(15)` gives 115% of the amount."""
        return Money(self.amount * (100 + percent) / 100)

    def __str__(self) -> str:
        return format(self.amount, "f")

    def __format__(self, spec: str) -> str:
        return format(str(self), spec)


@dataclass(frozen=True)
class Shipment:
    """One parcel, described the way every carrier's rate card needs it.

    Freight is hard because no two carriers rate on the same thing. One charges by weight,
    one by the space the parcel takes in the van, one by the zone it goes to. So the
    shipment carries all of it, and each rating algorithm reads the part it needs.

    - `from_zone`: where it is collected
    - `to_zone`: where it is going
    - `grams`: actual weight
    - `length_cm`, `width_cm`, `height_cm`: the three sides
    """

    from_zone: str
    to_zone: str
    grams: int
    length_cm: int
    width_cm: int
    height_cm: int

    def __post_init__(self) -> None:
        if self.grams < 1:
            raise ValueError("a shipment has to weigh something")

    @property
    def volume_cm3(self) -> int:
        return self.length_cm * self.width_cm * self.height_cm

    @property
    def desi_grams(self) -> int:
        """Volumetric weight, in grams, on the divisor Turkish carriers call desi.

        One desi is 3000 cubic centimeters, and it counts as one kilogram. A large, light
        parcel is charged as if it were heavy, because it costs the carrier space in the van,
        not load on the axle.
        """
        return self.volume_cm3 * 1000 // 3000

    @property
    def chargeable_grams(self) -> int:
        """The weight a carrier uses when it charges for whichever is greater."""
        return max(self.grams, self.desi_grams)

    @property
    def is_domestic(self) -> bool:
        return self.from_zone == self.to_zone


@dataclass(frozen=True)
class Quote:
    """What one carrier would charge for one shipment."""

    carrier: str
    price: Money

    def __str__(self) -> str:
        return f"{self.carrier:<10} {self.price:>8}"
