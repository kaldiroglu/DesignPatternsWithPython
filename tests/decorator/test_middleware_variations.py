"""The functional and fluent variations build the same chain as the classic one. They are
ways of writing the pattern, not other patterns, and these tests check that claim.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta

from printed import by

from dev.kaldiroglu.decorator.middleware import fluent, functional
from dev.kaldiroglu.decorator.middleware.classic import (
    CachingPriceFeed,
    LoggingPriceFeed,
    RetryingPriceFeed,
    TimingPriceFeed,
)
from dev.kaldiroglu.decorator.middleware.domain import (
    CallLog,
    ManualClock,
    Metrics,
    Quote,
    SimulatedRemotePriceFeed,
    manual_clock,
)
from dev.kaldiroglu.decorator.middleware.fluent import PriceFeedPipeline
from dev.kaldiroglu.decorator.middleware.functional import Handler

SKU = "SKU-200"
TTL = timedelta(seconds=60)


@dataclass(frozen=True)
class Fixtures:
    clock: ManualClock
    log: CallLog
    metrics: Metrics


@dataclass(frozen=True)
class Result:
    supplier_calls: int
    log_lines: int
    samples: int
    amount: str


def _run(assemble: Callable[[SimulatedRemotePriceFeed, Fixtures], Handler]) -> Result:
    """One scenario, an outage and then a repeat request, through the chain `assemble`
    builds."""
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    fixtures = Fixtures(clock, CallLog(), Metrics())
    ask = assemble(supplier, fixtures)

    supplier.fail_next(1)
    first = ask(SKU)
    ask(SKU)
    return Result(supplier.call_count, len(fixtures.log), len(fixtures.metrics),
                  str(first.amount))


def test_classic_functional_and_fluent_agree() -> None:
    """classic, functional and fluent build chains that behave the same"""
    classic = _run(lambda supplier, f: TimingPriceFeed(
        LoggingPriceFeed(
            CachingPriceFeed(
                RetryingPriceFeed(supplier, 3),
                f.clock, TTL),
            f.log, "orders"),
        f.clock, f.metrics).quote_for)
    by_functions = _run(lambda supplier, f: functional.apply(
        supplier.quote_for,
        functional.timing(f.clock, f.metrics),
        functional.logging(f.log, "orders"),
        functional.caching(f.clock, TTL),
        functional.retrying(3)))
    by_builder = _run(lambda supplier, f: PriceFeedPipeline.around(supplier)
                      .with_timing(f.clock, f.metrics)
                      .with_logging(f.log, "orders")
                      .with_cache(f.clock, TTL)
                      .with_retry(3)
                      .build().quote_for)

    assert classic == by_functions == by_builder == Result(2, 4, 2, "249.00")


def test_the_first_function_listed_is_the_outermost() -> None:
    """functional: the first middleware in the list is the outermost layer"""
    supplier = SimulatedRemotePriceFeed(manual_clock()).fail_next(1)
    log = CallLog()
    functional.apply(supplier.quote_for,
                     functional.logging(log, "orders"), functional.retrying(3))(SKU)

    reversed_supplier = SimulatedRemotePriceFeed(manual_clock()).fail_next(1)
    reversed_log = CallLog()
    functional.apply(reversed_supplier.quote_for,
                     functional.retrying(3), functional.logging(reversed_log, "orders"))(SKU)

    assert (len(log), len(reversed_log)) == (2, 4)


def test_a_plain_function_is_a_decorator() -> None:
    """functional: a decorator can be a plain function, with no class of its own"""
    supplier = SimulatedRemotePriceFeed(manual_clock())

    def uppercasing(sku: str) -> Quote:
        return supplier.quote_for(sku.upper())

    assert str(uppercasing("sku-200").amount) == "249.00"
    assert str(functional.apply(uppercasing, functional.retrying(3))("sku-200").amount) == "249.00"


def test_the_builder_reads_from_the_outside_in() -> None:
    """fluent: the builder reads top-down and builds the hand-written chain"""
    supplier = SimulatedRemotePriceFeed(manual_clock())
    log = CallLog()
    built = (PriceFeedPipeline.around(supplier)
             .with_logging(log, "orders")  # first listed, so outermost
             .with_retry(3)
             .build())

    assert isinstance(built, LoggingPriceFeed)
    assert isinstance(built.inner, RetryingPriceFeed)
    supplier.fail_next(1)
    built.quote_for(SKU)
    assert len(log) == 2  # logging outside the retry, as written


def test_one_caching_middleware_keeps_a_cache_for_each_handler() -> None:
    """functional: one caching middleware keeps a separate cache for each handler it wraps"""
    cache = functional.caching(manual_clock(), TTL)
    first = cache(lambda sku: Quote.of(sku, "1.00"))
    second = cache(lambda sku: Quote.of(sku, "2.00"))

    assert str(first("SKU-1").amount) == "1.00"
    assert str(second("SKU-1").amount) == "2.00"


def test_the_caching_middleware_time_limit_boundary() -> None:
    """functional: an entry is used until the time limit, and not at the limit itself"""
    clock = manual_clock()
    supplier = SimulatedRemotePriceFeed(clock)
    ask = functional.apply(supplier.quote_for, functional.caching(clock, TTL))
    tick = timedelta(microseconds=1)  # the smallest step a datetime can take

    ask("SKU-200")  # a miss; the entry is stored now
    clock.advance(TTL - tick)
    ask("SKU-200")  # one tick before the limit: a hit
    assert supplier.call_count == 1

    clock.advance(tick)
    ask("SKU-200")  # exactly at the limit: a miss
    assert supplier.call_count == 2


def test_the_at_sign_applies_a_middleware_to_a_def() -> None:
    """functional: `@retrying(3)` above a `def` wraps that function, as the module says"""
    supplier = SimulatedRemotePriceFeed(manual_clock()).fail_next(2)

    @functional.retrying(3)
    def ask(sku: str) -> Quote:
        return supplier.quote_for(sku)

    assert str(ask(SKU).amount) == "249.00"
    assert supplier.call_count == 3


# What the runs print


def test_functional_functional_chain_prints_the_slide() -> None:
    """the functional run: 2 supplier calls, and a function as a one-off decorator"""
    assert by(functional.functional_chain) == [
        "",
        "--- decorators as functions: no class per concern -----------------------",
        "  supplier calls : 2  (identical to the classic chain)",
        "  written as     : four functions, listed outermost first",
        "  ad-hoc decorator: SKU-200 = 249.00 EUR",
    ]


def test_fluent_fluent_chain_prints_the_slide() -> None:
    """the fluent run: 2 supplier calls"""
    assert by(fluent.fluent_chain) == [
        "",
        "--- the same chain, read in the order a request travels -----------------",
        "  supplier calls : 2  (identical again)",
        "  reads top-down instead of inside-out; the behavior is unchanged",
        "  unknown sku    : unknown sku: SKU-NOPE — not retried, because it is not retryable",
    ]
