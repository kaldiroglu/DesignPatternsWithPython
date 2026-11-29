"""Variation 2: the same Decorator with no class per concern.

A handler is any callable that takes an item and returns its quote: `Handler`. The bound
method `supplier.quote_for` is one. A middleware is a function that takes the next handler
and returns a new handler that wraps it: `Middleware`. That is the Decorator written with
plain functions. The roles are all still here: the function a middleware returns is the
ConcreteDecorator, and the handler it closes over is the component it holds.

`apply(base, *middleware)` builds the chain so that the first middleware listed is the
outermost: a request enters at the top of the list and travels down.

Python's own `@` syntax does the same thing to a function when its `def` runs:
`@retrying(3)` above a `def` replaces that function with the handler `retrying(3)` returns.
The chain here is built when the program runs, from a supplier that exists only then, so it
is built with `apply`.

Short concerns that keep no state read better as functions. A concern with real state, rules
and tests of its own, such as the cache, may read better as a class. Both are the Decorator.
"""

from collections.abc import Callable
from datetime import datetime, timedelta
from functools import reduce

from dev.kaldiroglu.decorator.middleware.console import section
from dev.kaldiroglu.decorator.middleware.domain import (
    CallLog,
    Clock,
    Metrics,
    PriceFeedError,
    Quote,
    SimulatedRemotePriceFeed,
    manual_clock,
)

type Handler = Callable[[str], Quote]
"""Anything that answers `handler(sku)` with a quote."""

type Middleware = Callable[[Handler], Handler]
"""A function that wraps a handler in a new one."""


def apply(base: Handler, *middleware: Middleware) -> Handler:
    """Wraps `base` in `middleware`, the first listed outermost.

    The last middleware is applied first, so that it ends up innermost.
    """
    return reduce(lambda handler, wrap: wrap(handler), reversed(middleware), base)


def logging(log: CallLog, name: str) -> Middleware:
    """Writes a line before the call and a line after it, and records a failure."""
    def wrap(next_handler: Handler) -> Handler:
        def handler(sku: str) -> Quote:
            log.record(f"{name}: asking for {sku}")
            try:
                quote = next_handler(sku)
            except PriceFeedError as error:
                log.record(f"{name}: failed for {sku} — {error}")
                raise
            log.record(f"{name}: got {quote}")
            return quote
        return handler
    return wrap


def timing(clock: Clock, metrics: Metrics) -> Middleware:
    """Records how long each call took, failures included."""
    def wrap(next_handler: Handler) -> Handler:
        def handler(sku: str) -> Quote:
            started_at = clock.now()
            try:
                return next_handler(sku)
            finally:
                metrics.record(sku, clock.now() - started_at)
        return handler
    return wrap


def retrying(max_attempts: int) -> Middleware:
    """Calls the next handler again when the failure is worth trying again."""
    def wrap(next_handler: Handler) -> Handler:
        def handler(sku: str) -> Quote:
            for _ in range(max_attempts):
                try:
                    return next_handler(sku)
                except PriceFeedError as error:
                    if not error.retryable:
                        raise
                    last = error
            raise last
        return handler
    return wrap


def caching(clock: Clock, ttl: timedelta) -> Middleware:
    """Answers from memory while an entry is still fresh.

    The entries live in the closure of `wrap`, made once for each handler this middleware
    wraps: the same lifetime a `CachingPriceFeed` object would have.
    """
    def wrap(next_handler: Handler) -> Handler:
        quotes: dict[str, Quote] = {}
        stored_at: dict[str, datetime] = {}

        def handler(sku: str) -> Quote:
            at = stored_at.get(sku)
            if at is not None and clock.now() - at < ttl:
                return quotes[sku]
            quote = next_handler(sku)
            quotes[sku] = quote
            stored_at[sku] = clock.now()
            return quote
        return handler
    return wrap


def functional_chain() -> None:
    """Decorators as functions: no class per concern."""
    section("decorators as functions: no class per concern")
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    log = CallLog()
    metrics = Metrics()

    feed = apply(supplier.quote_for,
                 timing(clock, metrics),  # outermost
                 logging(log, "orders"),
                 caching(clock, timedelta(seconds=60)),
                 retrying(3))  # innermost

    supplier.fail_next(1)
    feed("SKU-200")
    feed("SKU-200")

    print(f"  supplier calls : {supplier.call_count}  (identical to the classic chain)")
    print("  written as     : four functions, listed outermost first")

    # A one-off concern needs no middleware factory: any function that calls the chain will do.
    def with_uppercase_sku(sku: str) -> Quote:
        return feed(sku.upper())

    print(f"  ad-hoc decorator: {with_uppercase_sku('sku-200')}")
