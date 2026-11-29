"""A market data feed: a hundred thousand price ticks for four instruments.

`problem` is the design without the pattern: every `Quote` carries the whole description
of its instrument, decoded again from the wire for every tick, so a hundred thousand ticks
hold a hundred thousand symbol objects. `solution` is the Flyweight: an `Instrument` holds
the description once, an `InstrumentRegistry` keeps one for each symbol, and a `Quote`
holds the prices and the shared instrument.
"""
