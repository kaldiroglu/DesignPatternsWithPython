"""Four carriers, four ways of reaching a price, and two shipments they disagree about.

Every figure the slides quote is measured here.
"""

import pytest
from printed import by

from dev.kaldiroglu.strategy.freight import solution
from dev.kaldiroglu.strategy.freight.domain import Money, Shipment
from dev.kaldiroglu.strategy.freight.solution import (
    Band,
    ByDesi,
    ByWeightBand,
    ByZone,
    FlatRate,
    RateCard,
    ShippingDesk,
    todays_carriers,
)

# A large, light parcel: light on the scale, expensive in the van.
PILLOW = Shipment("TR", "TR", 900, 50, 40, 30)

# A small, heavy one: the opposite case.
BOOKS = Shipment("TR", "TR", 4200, 25, 20, 10)


def desi() -> ByDesi:
    return ByDesi("Yurtici", Money("38.00"), 1)


def bands() -> ByWeightBand:
    return ByWeightBand("Aras",
                        [Band(1000, Money("45.00")), Band(5000, Money("70.00")),
                         Band(10000, Money("110.00"))],
                        Money("190.00"))


def zones() -> ByZone:
    return ByZone("UPS", {"TR": Money("60.00"), "DE": Money("240.00")}, Money("12.00"), 15)


def flat() -> FlatRate:
    return FlatRate("Marketplace", Money("89.90"))


def test_desi_is_about_space() -> None:
    """volume, not weight: a pillow is charged as twenty kilos"""
    # 50 x 40 x 30 is 60,000 cm3, which is 20 desi, so 20 kg chargeable against 0.9 kg
    # actual. That gap is the reason the domestic carriers rate this way.
    assert PILLOW.volume_cm3 == 60_000
    assert PILLOW.desi_grams == 20_000
    assert PILLOW.chargeable_grams == 20_000
    assert desi().quote(PILLOW) == Money("760.00")  # 20 x 38.00


def test_desi_falls_back_to_weight() -> None:
    """the same card charges the heavy parcel by its weight instead"""
    # 25 x 20 x 10 is 5,000 cm3, under two desi, so the 4.2 kg on the scale wins.
    assert BOOKS.desi_grams == 1_666
    assert BOOKS.chargeable_grams == 4_200
    assert desi().quote(BOOKS) == Money("190.00")  # 5 x 38.00, rounded up


def test_bands_are_a_lookup_not_a_rate() -> None:
    """a band table steps: one gram over an edge costs a whole band more"""
    assert bands().quote(BOOKS) == Money("70.00")  # 4.2 kg, the 5 kg band

    just_over = Shipment("TR", "TR", 5_001, 10, 10, 10)
    assert bands().quote(Shipment("TR", "TR", 5_000, 10, 10, 10)) == Money("70.00")
    assert bands().quote(just_over) == Money("110.00")

    # A rate per kilo cannot express that, which is why the protocol is a method.
    assert bands().quote(just_over) != bands().quote(BOOKS)


def test_zones_add_a_surcharge() -> None:
    """a zone card prices the route first and the parcel second"""
    # 60.00 base + 5 kg x 12.00 = 120.00, then 15% fuel = 138.00
    assert zones().quote(BOOKS) == Money("138.00")


def test_the_surcharge_is_one_cards_business() -> None:
    """the fuel feed moves one card, and nothing else"""
    ups = zones()
    before = ups.quote(BOOKS)

    ups.fuel_surcharge_percent = 30

    assert before == Money("138.00")
    assert ups.quote(BOOKS) == Money("156.00")  # 120.00 + 30%
    assert desi().quote(BOOKS) == Money("190.00")  # not changed


def test_flat_rate_ignores_everything() -> None:
    """a card may ignore the shipment entirely and still be a card"""
    assert flat().quote(PILLOW) == flat().quote(BOOKS)
    assert flat().quote(PILLOW) == Money("89.90")


def test_the_cheapest_is_not_always_the_same_carrier() -> None:
    """one desk, four carriers, and the cheapest depends on the parcel"""
    board = todays_carriers()
    for_pillow = board.quote_all(PILLOW)
    for_books = board.quote_all(BOOKS)

    assert len(for_pillow) == 4
    assert [quote.carrier for quote in for_pillow] == ["Yurtici", "Aras", "UPS", "Marketplace"]

    # Both parcels priced by all four. Every figure here is on a slide.
    assert [quote.price for quote in for_pillow] == [
        Money("760.00"), Money("190.00"), Money("345.00"), Money("89.90")]
    assert [quote.price for quote in for_books] == [
        Money("190.00"), Money("70.00"), Money("138.00"), Money("89.90")]

    # The flat rate wins the big light parcel by far; the band table wins the small heavy
    # one. That is why the board holds four cards and does not pick one.
    assert board.cheapest_for(PILLOW).carrier == "Marketplace"
    assert board.cheapest_for(BOOKS).carrier == "Aras"
    assert board.cheapest_for(PILLOW).carrier != board.cheapest_for(BOOKS).carrier


def test_adding_a_carrier() -> None:
    """a fifth carrier is one class, and the board is the only edit"""

    class Bike:
        carrier = "Kurye"

        def quote(self, shipment: Shipment) -> Money:
            return (Money("35.00")
                    if shipment.is_domestic and shipment.chargeable_grams <= 5_000
                    else Money("999.00"))

    with_bike = todays_carriers().add(Bike())

    assert isinstance(Bike(), RateCard), "a carrier name and a quote method make it a card"
    assert len(with_bike) == 5
    assert with_bike.cheapest_for(BOOKS).carrier == "Kurye"
    assert with_bike.cheapest_for(BOOKS).price == Money("35.00")


def test_unserved_zones_are_rejected() -> None:
    """a carrier that does not serve the destination says so"""
    to_japan = Shipment("TR", "JP", 2_000, 20, 20, 20)
    with pytest.raises(ValueError, match="UPS does not serve JP"):
        zones().quote(to_japan)


def test_the_desk_only_forwards() -> None:
    """the context holds a card and never asks what kind it is"""
    desk = ShippingDesk(desi())
    assert desk.card.carrier == "Yurtici"

    desk.card = flat()  # the same desk

    assert desk.card.carrier == "Marketplace"
    assert desk.book(PILLOW).price == Money("89.90")
    assert all(isinstance(field, RateCard) for field in vars(desk).values())


def test_the_run_prints_both_parcels() -> None:
    """the freight run prints both parcels, four quotes each, and the cheapest carrier"""
    assert by(solution.quote_two_parcels) == [
        "The pillow: 900 g, but charged as 20000 g by volume",
        "  Yurtici      760.00",
        "  Aras         190.00",
        "  UPS          345.00",
        "  Marketplace    89.90",
        "  Cheapest: Marketplace",
        "The books: 4200 g",
        "  Yurtici      190.00",
        "  Aras          70.00",
        "  UPS          138.00",
        "  Marketplace    89.90",
        "  Cheapest: Aras",
    ]
