*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Decorator — a price feed with logging, timing, retrying, caching and rate limiting

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main example. An order system asks a supplier's remote service for the price of an
item. Around that one call it needs five concerns: logging, timing, retrying, caching and
rate limiting. Different callers need different subsets, in different orders, and a
vendor's own feed, marked `@final`, must get the same concerns.

## The modules

| Module | What it shows |
|---|---|
| `domain` | `Quote`, the `PriceFeed` protocol, the errors, a manual clock, the log and metrics, and two suppliers |
| `console` | The headings the runs print |
| `copy_paste` | Design 1: the concerns copied into each call site |
| `flags` | Design 2: one class with five switches |
| `subclasses` | Design 3: a subclass for each concern and each combination |
| `classic` | The Decorator: `PriceFeedDecorator` and one class for each concern |
| `ordering` | The same decorators in two orders, four times |
| `functional` | The Decorator written with plain functions |
| `fluent` | A builder that nests the classic decorators |
| `every_design` | Every run above, under four headings |

## Without the pattern

![Without the pattern](uml/Decorator%20-%20Price%20Feed%20(Problem)%20-%20Class%20Diagram.png)

All three designs give the right price. What they cost:

- Copy-paste: `price_for_order` and `price_for_reorder` hold the same concerns, and they
  have drifted. For the same failure the order path writes 3 log lines and the reorder
  path 2, and the reorder cache never answers, because it does not store the time.
- Flags: `FlaggedPriceFeed` takes 13 parameters, 5 of them switches, so it can be set in
  32 ways. The order of the concerns is fixed in `quote_for`: the retry loop is inside the
  rate limiter, so a limit of 3 let 9 supplier calls through.
- Subclasses: the order is fixed in the inheritance chain, and every order is a class: 4
  for two concerns, 15 for three, 325 for five. No class holds a feed, so the final vendor
  feed cannot take the supplier's place.

## The Decorator

![The Decorator](uml/Decorator%20-%20Price%20Feed%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `PriceFeed` | Component | A protocol with `quote_for(sku)` |
| `SimulatedRemotePriceFeed`, `VendorPriceFeed` | ConcreteComponent | The supplier and the vendor's final feed |
| `PriceFeedDecorator` | Decorator | Holds the next feed in `inner`, and forwards to it |
| `LoggingPriceFeed`, `TimingPriceFeed`, `RetryingPriceFeed`, `CachingPriceFeed`, `RateLimitingPriceFeed` | ConcreteDecorator | One concern each |

- Each decorator can be tested alone, and each works on the vendor's final feed.
- A decorator need not forward exactly once: logging and timing forward once, the retry
  one or more times, and the cache not at all on a hit.
- The order is chosen where the chain is built. Logging outside the retry writes 2 lines,
  inside it 4. Timing outside the cache measures 200 ms and then 0 ms, inside it one call
  of 200 ms. A rate limiter outside the cache counts 3 requests, inside it 1 call. Cache
  and retry in either order give 2 supplier calls.
- `PriceFeedDecorator` is a plain base class: it holds the forwarding all five share. GoF
  implementation issue 2 (omitting the abstract Decorator class), p. 179, says it is not
  needed when there is only one responsibility to add.

## Two variations

- `functional`: a handler is any callable from an item to its quote, and a middleware is
  a function from a handler to a handler. `apply(base, *middleware)` nests them, the first
  listed outermost. The same `@retrying(3)` placed above a `def` wraps that function.
- `fluent`: `PriceFeedPipeline.around(supplier).with_timing(...).with_logging(...)` reads
  from the outside in, and `build()` makes the same chain of classic decorators.

All three ways make 2 supplier calls, 4 log lines and 2 timing samples for the same
requests.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `middleware-problem-copy-paste` | `copy_paste.copy_paste` | 3 log lines against 2 |
| `middleware-problem-flags` | `flags.flags` | 5 booleans and 32 configurations |
| `middleware-problem-flags-rate-limit` | `flags.flags_rate_limit` | 3 requests counted, 9 supplier calls |
| `middleware-problem-subclasses` | `subclasses.subclass_chain` | 325 classes for every order |
| `middleware-classic` | `classic.classic_chain` | 2 supplier calls and 4 log lines |
| `middleware-ordering-logging` | `ordering.logging_order` | Logging outside and inside the retry |
| `middleware-ordering-timing` | `ordering.timing_order` | Timing outside and inside the cache |
| `middleware-ordering-cache-retry` | `ordering.cache_retry_order` | Cache and retry in both orders |
| `middleware-rate-limit` | `ordering.rate_limit_placement` | The limiter outside and inside the cache |
| `middleware-vendor` | `classic.vendor_feed` | 1 vendor call for 2 requests |
| `middleware-functional` | `functional.functional_chain` | The chain as functions |
| `middleware-fluent` | `fluent.fluent_chain` | The chain from a builder |
| `middleware-every-design` | `every_design.every_design` | All of the above, under four headings |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/decorator/test_middleware_problem.py tests/decorator/test_middleware_classic.py tests/decorator/test_middleware_ordering.py tests/decorator/test_middleware_variations.py tests/decorator/test_middleware_comparison.py
uv run python -m dev.kaldiroglu.decorator middleware-problem-flags-rate-limit
uv run python -m dev.kaldiroglu.decorator middleware-classic
```
