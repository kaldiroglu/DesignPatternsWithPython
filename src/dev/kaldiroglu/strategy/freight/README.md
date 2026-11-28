*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-27*

# Strategy — freight quoting

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Four carriers, four ways of reaching a price, and one parcel they disagree about.

This example has **no problem module**. When it appears, the audience has already seen
the branch, the enum and the class per case twice. A third time teaches nothing. What it
adds is a family whose members have nothing in common inside.

![The rate cards](uml/Strategy%20-%20Freight%20(Solution)%20-%20Class%20Diagram.png)

## The modules

| Module | What is in it |
|---|---|
| `domain.py` | `Money`, `Shipment` and `Quote`. |
| `solution.py` | The `RateCard` protocol, four rate cards, `ShippingDesk` (the Context), `CarrierBoard`, and `todays_carriers()`. |

## The rate cards

| Card | How it prices | Why it is here |
|---|---|---|
| `ByDesi` | Volume divided by 3000, billed as kilos, whichever of desi and actual weight is greater | The domestic method. A pillow costs what a stone slab costs if it fills the same box. |
| `ByWeightBand` | A printed table of `Band` rows, one price each | Not a rate at all; a lookup. One gram over a band's limit costs a whole band more. |
| `ByZone` | A base price for the route, plus a rate per kilo, plus a fuel surcharge | Holds state the others do not: `fuel_surcharge_percent` follows the oil price, not the contract. |
| `FlatRate` | One price, whatever it is | A strategy may ignore its input completely and still be a strategy. |

`ByWeightBand` is the card that decides the protocol. Three of the four could have been
written as `per_kilo() -> Money`, and it could not. The pricing example teaches the same
lesson with buy-two-get-one; here the unusual case is the normal one.

## The measured comparison

The same two parcels, priced by all four. `tests/strategy/test_freight.py` asserts every
figure:

| | pillow · 0.9 kg, 20 desi | books · 4.2 kg, 1.7 desi |
|---|---|---|
| `Yurtici` (desi) | 760.00 | 190.00 |
| `Aras` (bands) | 190.00 | 70.00 |
| `UPS` (zones) | 345.00 | 138.00 |
| `Marketplace` (flat) | 89.90 | 89.90 |

The flat rate is cheapest for the pillow, and the band table is cheapest for the books.

**The cheapest carrier is not the same carrier.** That is why the desk holds a family of
cards and not one contract, and why `CarrierBoard` exists: something must choose, and it
should be neither the cards nor the desk.

The flat rate is 89.90, not 59.90, for this reason. At 59.90 it won both parcels, and a
comparison whose answer never changes shows nothing.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/strategy/test_freight.py

uv run python -m dev.kaldiroglu.strategy freight   # solution.quote_two_parcels
```
