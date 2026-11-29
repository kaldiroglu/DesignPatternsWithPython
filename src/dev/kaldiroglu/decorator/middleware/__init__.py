"""Five cross-cutting concerns around one remote call: an order system asks a supplier for
a price, and logging, timing, retrying, caching and a call quota arrive around that call.

`domain` holds the price feed, the quote, the errors and the measuring instruments: a
supplier that counts its calls, a clock that moves only when told, a log and metrics that
keep what they record. The three designs without the pattern are `copy_paste`, `flags` and
`subclasses`. The Decorator is `classic`, a class for each concern, with `ordering`
measuring what the order of the decorators changes; `functional` writes the same chain with
plain functions, and `fluent` lists it in the order a request travels. `every_design` runs
them all, and `console` prints their headings.
"""
