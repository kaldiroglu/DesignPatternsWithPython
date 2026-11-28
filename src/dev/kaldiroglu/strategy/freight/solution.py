"""The pattern: four carriers, four ways of reaching a price, and one desk that books them.

This example has no problem stage. Its point is a family whose members have nothing in
common inside, which is what decides the shape of the Strategy. GoF roles: `RateCard` is
the Strategy, the four cards are ConcreteStrategies, and `ShippingDesk` is the Context.
"""

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol, Self, runtime_checkable

from dev.kaldiroglu.strategy.freight.domain import Money, Quote, Shipment


def _kilos_rounded_up(grams: int) -> int:
    return -(-grams // 1000)


@runtime_checkable
class RateCard(Protocol):
    """The Strategy: one carrier's way of pricing a shipment.

    Two members, and both are about the algorithm. A rate card is given a shipment and
    answers what it charges. It does not know which other carriers exist, does not decide
    whether it should be the carrier used, and does not know that its quote is compared with
    others.

    The protocol is not "price per kilo", on purpose. Three of the four cards could be
    written that way, and `ByWeightBand` could not. The pricing example teaches the same
    lesson with buy-two-get-one: you choose the shape of the protocol when you know least
    about the family.
    """

    @property
    def carrier(self) -> str:
        """The carrier's name, for the quote and the audit trail."""
        ...

    def quote(self, shipment: Shipment) -> Money:
        """What this carrier charges to move the shipment."""
        ...


@dataclass(frozen=True)
class ByDesi:
    """A ConcreteStrategy: charge for the space the parcel takes, not for what it weighs.

    The domestic carriers rate on desi (volume divided by three thousand). They bill
    whichever of desi and actual weight is greater, rounded up to the next unit. A pillow
    and a stone slab cost the same to send if they fill the same box.
    """

    carrier: str
    per_unit: Money
    minimum_units: int

    def quote(self, shipment: Shipment) -> Money:
        units = max(self.minimum_units, _kilos_rounded_up(shipment.chargeable_grams))
        return self.per_unit * units


@dataclass(frozen=True)
class Band:
    """One row of a `ByWeightBand` table: everything up to `up_to_grams` costs `price`."""

    up_to_grams: int
    price: Money


@dataclass(frozen=True)
class ByWeightBand:
    """A ConcreteStrategy: a printed table of weight bands, and a price for each.

    This is not a rate at all; it is a lookup. The price does not rise smoothly with weight.
    It rises in steps, and a parcel one gram over a band's upper limit costs a whole band
    more. A protocol shaped as `per_kilo() -> Money` could not express this card.
    """

    carrier: str
    bands: Sequence[Band]
    overflow_price: Money

    def __post_init__(self) -> None:
        object.__setattr__(self, "bands",
                           tuple(sorted(self.bands, key=lambda band: band.up_to_grams)))

    def quote(self, shipment: Shipment) -> Money:
        grams = shipment.chargeable_grams
        return next((band.price for band in self.bands if grams <= band.up_to_grams),
                    self.overflow_price)


@dataclass
class ByZone:
    """A ConcreteStrategy: a base price for the route, plus a rate for every kilo.

    The international carriers price the distance first and the parcel second. Then they add
    a fuel surcharge that changes with the oil price, not with anything about the shipment.
    The surcharge is why this card holds state the others do not: a price feed updates
    `fuel_surcharge_percent`, not a contract. No shipment, no quote and no other carrier is
    affected when it does.
    """

    carrier: str
    zone_base: Mapping[str, Money]
    per_kilo: Money
    fuel_surcharge_percent: int

    def quote(self, shipment: Shipment) -> Money:
        if shipment.to_zone not in self.zone_base:
            raise ValueError(f"{self.carrier} does not serve {shipment.to_zone}")
        kilos = _kilos_rounded_up(shipment.chargeable_grams)
        price = self.zone_base[shipment.to_zone] + self.per_kilo * kilos
        return price.percent_more(self.fuel_surcharge_percent)


@dataclass(frozen=True)
class FlatRate:
    """A ConcreteStrategy: one price, whatever the parcel is and wherever it goes.

    A marketplace agrees this card for its sellers. It shows that a strategy may ignore its
    input completely and still be a strategy. It is also the card that often wins on small
    parcels and loses badly on large ones, which is why a comparison is needed at all.
    """

    carrier: str
    price: Money

    def quote(self, shipment: Shipment) -> Money:
        return self.price


@dataclass
class ShippingDesk:
    """The Context: books a shipment with whichever carrier it was given.

    One field, and no branch. The desk does not know how the price was reached and cannot
    find out. So a carrier can be added, repriced or dropped without opening this class.
    Contracts change with `desk.card = another_card`; the desk does not.
    """

    card: RateCard

    def book(self, shipment: Shipment) -> Quote:
        return Quote(self.card.carrier, self.card.quote(shipment))


class CarrierBoard:
    """Every carrier under contract today, and the object that chooses between them.

    It has the same shape as `pricing.solution.CampaignBook`, in a different domain, for
    the same reason: something must decide which strategy is in use, and it should be
    neither the strategies nor the context. A carrier signed on Monday is one line of setup
    here; a carrier dropped is one line removed. No rate card and no desk changes.

    This class never asks a card what kind of card it is. It asks each of them for a price
    and compares the numbers.
    """

    def __init__(self, *cards: RateCard) -> None:
        self._cards = list(cards)

    def add(self, card: RateCard) -> Self:
        self._cards.append(card)
        return self

    def __len__(self) -> int:
        return len(self._cards)

    def __iter__(self) -> Iterator[RateCard]:
        return iter(self._cards)

    def quote_all(self, shipment: Shipment) -> list[Quote]:
        """What every carrier would charge, in the order they were added."""
        desk = ShippingDesk(self._cards[0])
        quotes = []
        for card in self._cards:
            desk.card = card  # one desk, every carrier
            quotes.append(desk.book(shipment))
        return quotes

    def cheapest_for(self, shipment: Shipment) -> Quote:
        """The cheapest quote. On a tie, the carrier added first wins."""
        return min(self.quote_all(shipment), key=lambda quote: quote.price)


def todays_carriers() -> CarrierBoard:
    """The four carriers under contract, with the rates the course quotes."""
    return CarrierBoard(
        ByDesi("Yurtici", Money("38.00"), 1),
        ByWeightBand("Aras",
                     [Band(1000, Money("45.00")), Band(5000, Money("70.00")),
                      Band(10000, Money("110.00"))],
                     Money("190.00")),
        ByZone("UPS", {"TR": Money("60.00"), "DE": Money("240.00")}, Money("12.00"), 15),
        FlatRate("Marketplace", Money("89.90")),
    )


def quote_two_parcels() -> None:
    """Quotes a pillow and a box of books with four carriers whose rate cards have nothing in common."""
    pillow = Shipment("TR", "TR", 900, 50, 40, 30)
    books = Shipment("TR", "TR", 4200, 25, 20, 10)
    board = todays_carriers()

    print(f"The pillow: 900 g, but charged as {pillow.chargeable_grams} g by volume")
    for quote in board.quote_all(pillow):
        print(f"  {quote}")
    print(f"  Cheapest: {board.cheapest_for(pillow).carrier}")

    print(f"The books: {books.chargeable_grams} g")
    for quote in board.quote_all(books):
        print(f"  {quote}")
    print(f"  Cheapest: {board.cheapest_for(books).carrier}")
