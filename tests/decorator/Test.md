*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Tests — Decorator

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

192 pytest tests in fourteen test modules, in one flat folder. They check every figure and
every printed line of the Decorator examples: the price feed without the pattern and with
it, the order of the decorators, the functional and fluent variations, the toast shop,
GoF's text view and streams, the standard library's streams, the homework, what a type
checker says about a missing component and a final class, and that the runner starts
every run.

All 192 are **unit tests**: no network, and no file written outside pytest's and the
standard library's temporary folders. Six of them run mypy on a small module that each one
writes, and thirty-four start the runner in a separate Python process, as a trainer does in
class. The folder runs in about two seconds.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_middleware_problem.py` | 19 | Copy-paste: 3 log lines against 2 for the same failure, and a reorder cache that never answers, even five hours later, while the order path caches. Flags: everything on gives 2 supplier calls; with the cache on, the second timing sample is 0 ms, with it off 200 ms; the switches give 32 settings, counted by listing them; a limit of 3 lets 9 supplier calls through; the constructor has 13 parameters, 5 of them `bool`. Subclasses: the combination class works; every order is a class, 4, 15, 64 and 325, counted by listing the orders, and 31 without order; no subclass holds a feed, and the vendor feed is final. Copy-paste and flags work on the vendor feed. What the four problem runs print. |
| `test_middleware_classic.py` | 18 | Each decorator alone: logging, timing (failures too), retrying (again, giving up, not for an unknown item), caching (hits, expiry, no stored failure), rate limiting (refused, then allowed after the window). Decorators nest; they work on the final vendor feed and on any supplier; logging inside the cache sees 2 lines, outside 4. The decorated feed is another object. A retry needs at least one attempt. Five ConcreteDecorators, counted from the module. Only the cache and the retry choose how often to forward. What the two runs print. |
| `test_middleware_ordering.py` | 8 | Logging outside the retry 2 lines, inside 4; timing outside the cache 200 ms then 0 ms, inside one sample; a rate limiter outside the cache counts 3, inside 1; cache and retry give 2 supplier calls in either order. What the four runs print. |
| `test_middleware_variations.py` | 8 | Classic, functional and fluent give 2 supplier calls, 4 log lines, 2 samples and 249.00. The first function listed is outermost. A plain function is a decorator. The builder's first layer is outermost. One caching middleware keeps a cache for each handler. `@retrying(3)` above a `def` wraps it. What the two runs print. |
| `test_middleware_comparison.py` | 3 | Flags, subclasses and decorators give the same quote from 2 supplier calls. A sixth concern is one new class, and a sixth switch doubles the settings to 64. What the run of every design prints. |
| `test_toast_problem.py` | 9 | The five menu prices; tomato's 2 written twice; `CheeseSausageToast` takes from neither parent, and a class with both as bases still costs 8; 31 combinations, counted by listing them; a toast has no member to take a topping. What the three runs print. |
| `test_toast_solution.py` | 16 | A topped toast is a `Toastable`; 5 for bread and 16 for the Ayvalik toast; the toppings innermost first, as a tuple made on each call; a topping holds only its component; cheese twice is 11, three times 14; the promotion gives 12 outside and 14 inside, is not a topping, and is frozen; each bread its own name; five topping classes. What the five runs print. |
| `test_gof_visual.py` | 16 | By subclassing: each view draws what its name says; each order needs a class; the border comes with the class; the scrollbar is written in two classes. By decorating: one decorator, one thing; two orders, two pictures; a border twice; a decorator added to a view that exists; another object; the Component holds no data. Both designs draw the same; a third embellishment is eleven more classes against one, which the test writes and runs. What the three runs print. |
| `test_skin_and_guts.py` | 7 | The `match` and the strategy draw the same border for each of the three styles; the styles differ; a fourth style is a new class; the styled decorator names no concrete style and has no `match`; the text view knows nothing of borders. |
| `test_gof_stream.py` | 17 | Compressing and 7-bit folding; the subclasses' bytes; two subclasses with the same body; one decorator for both destinations; GoF's chain writes `12 3a cafe`; two orders, two results; `close` flushes outward; a full buffer flushes; each link buffers alone; both designs write the same bytes; six classes against four; the payload. What the five runs print. |
| `test_stdlib_io.py` | 6 | The plain stack reads back $646.82; the gzip stack writes fewer bytes, a gzip file, and the same invoice; the standard library's wrappers hold the stream under them, `FileIO` holds none, and a `Pickler` is not a stream; `GzipFile` leaves the file open; 274 bytes, counted from the rows. What the run prints. |
| `test_homework.py` | 22 | The invoice pipeline: the round trip; encrypting first loses the compression; the checksum covers only the bytes under it; a changed byte is caught; a wrong read chain fails; the plain invoice has two methods and no data. The fee engine: 110.50; a voucher gives 120.60 and 122.60; a percentage gives 119.34 both ways on this basket, and 0.06 against 0.05 on 0.05; two places, half up; a voucher stops at 0.00. The power-ups: 10, 20, 40 and 34; poison stops at 0; berserk gives 25; the stack gives 34; revoked from the middle, 40; lapsed, 20 and 10; a new chain each time, and a component that cannot be replaced. What the three runs print. |
| `test_type_checker.py` | 6 | mypy refuses `None` as the component of `RetryingPriceFeed`, `Cheese` and `BorderDecorator`, and a subclass of `VendorPriceFeed`, word for word. It accepts decorators around the vendor feed, and refuses a `Promotion` among the toppings. |
| `test_runner.py` | 37 | With no name, the runner lists all 33 runs, the summaries in one column. Each of the 33 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. There are 33 runs, each a different function. |
| **Total** | **192** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results. Each reads code
with `printed.tidy_code_of`, which leaves out comments and docstrings.

- `test_only_the_cache_and_the_retry_choose_how_often_to_forward` proves that
  `LoggingPriceFeed`, `TimingPriceFeed` and `RateLimitingPriceFeed` call the next feed once
  and have no `for` or `while` loop.
- `test_the_styled_decorator_names_no_concrete_style` proves that `StyledBorderDecorator`
  names none of `SolidBorder`, `DashedBorder` and `ThickBorder`, and has no `match`.
- `test_the_wrapped_view_knows_nothing_of_borders` proves that `TextView` names no style and
  no `stroke`.

On 2026-11-29 each was tried against a changed copy of its module, and each failed as it
should, alone in the folder: `LoggingPriceFeed.quote_for` was given the lines
`for _ in range(1): pass`; `StyledBorderDecorator.draw` the line `_unused = SolidBorder`;
and `TextView.__init__` the line `self._stroke: object = None`. Each file was then put back
and compared with `cmp`.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each run test
  compares the whole list. A run that calls other runs is compared with their lines, joined.
- **The type checker as a witness.** `test_type_checker.py` writes a small module into
  pytest's temporary folder, runs `mypy.api` on it with `MYPYPATH` set to `src/`, and
  compares the error messages. One mypy cache serves the module.
- **Nothing left to chance.** Each supplier runs on a manual clock, failures are scripted,
  the gzip header has no time in it, and the key stream comes from a seeded
  `random.Random`. No test reads a default `repr` or depends on the order of a set.
- **Counted, not restated.** The 32 settings, the 325 orders, the 31 combinations, the
  six and four stream classes and the 274 bytes are counted from the code or by listing
  what they count.

## Run it with

```bash
cd "Design Patterns with Python"

# all 192
uv run pytest tests/decorator

# one example
uv run pytest tests/decorator/test_toast_solution.py

# the type checker
uv run pytest tests/decorator/test_type_checker.py

# the runner
uv run pytest tests/decorator/test_runner.py
```
