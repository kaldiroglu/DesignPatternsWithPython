"""A stock price with three readers: a chart, a ticker and an alert that must fire whenever
the price reaches 105.

`common` holds the three screens and the feed of stages two and three. `direct`, `polling`
and `change_only` are the three designs without the pattern, one module per stage.
`solution` is the pattern: a `PriceFeed` that tells its listeners about every change.
"""
