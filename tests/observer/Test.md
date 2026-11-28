*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Tests — Observer

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

52 pytest tests in seven test modules, in one flat folder. They check every figure and every
printed line of the Observer examples: the three price designs without the pattern and the
spike that stage three misses, the feed with listeners, GoF's clock timer before and after
the pattern, the magazines, the invoice with an `Observable` base class, the homework, what
each run prints, and that the runner starts every run.

All 52 are **unit tests**: no network and no files written. Fifteen start the runner in a
separate Python process, as a trainer does in class. The stage-two and stage-three runs
start a real thread and wait in real time. `test_price_problem.py` runs each once, and
`test_runner.py` runs each twice, in its own process and in the test's, so this folder
takes several seconds.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_price_problem.py` | 10 | Stage one sees every price, and its feed's fields are the three screens. Stage two: the feed holds only numbers, and the chart draws the same price again. The readers of stages two and three hold every screen. Stage three: 100 reads in ten seconds, three of the four changes seen, no 106, no alert; an unchanged price costs one read and no work. The readers are threads, and stop when asked. What the four problem runs print. |
| `test_price_solution.py` | 9 | With listeners the chart shows all four prices and the alert fires. The listener protocol has one member, `__call__`, and a lambda is a listener. An unchanged price tells nobody. Unsubscribing, also from inside a notification. The price is set before the listeners are told. The feed knows only the listener protocol, and no screen holds the feed. What the two solution runs print. |
| `test_clock_timer.py` | 7 | The timer without the pattern draws both clocks. The clocks with the pattern draw the same screen. Closing a clock detaches it. The pull model: `update` takes only the subject, and 3725 ticks are 1 hour, 2 minutes and 5 seconds. The timer knows nothing about clocks. What the two gof runs print. |
| `test_publisher.py` | 4 | One publish, two reactions. A person on both magazines, and a removed subscriber is not told. A subscriber that leaves inside `receive` does not cost the next one the issue. What the run prints, with today's date. |
| `test_invoice.py` | 4 | The boss is added first and told second. What the run prints. Without `set_changed`, `notify_observers` tells nobody, and it clears the flag. `Observable` is a class and `Invoice`'s base, and `Invoice` inherits the subject's code. |
| `test_homework.py` | 3 | What each of the three homework runs prints. |
| `test_runner.py` | 15 | With no name, the runner lists all 13 runs. Each of the 13 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **52** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results.

Two read source code. `printed.tidy_code_of` takes a class and returns its code without
comments and docstrings:

- `test_the_feed_knows_only_the_listener_type` finds none of `Chart`, `Ticker` and
  `PriceAlert` in `PriceFeed`.
- `test_the_timer_knows_no_clock` finds neither `DigitalClock` nor `AnalogClock` in
  `ClockTimer` or in `Subject`.

The others inspect objects: `typing.get_type_hints` (which types a class's fields have),
`vars()` of an object (which objects it holds), `typing.get_protocol_members`,
`isinstance` with a protocol, `__mro__` and `__bases__`.

On 2026-11-28 the two checks were tried against a changed copy of the code, and each
failed as it should; the file was then put back and compared with `cmp`: an
`isinstance(listener, Chart)` in `PriceFeed.subscribe`; a `print(DigitalClock)` in
`ClockTimer.tick`; a use of `AnalogClock` in `Subject.notify`.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list. The screens print `True` and `False`, as Python does.
- **Threads.** The stage-two run takes a `second` argument, and its test passes `0.2`, so
  the thread polls every 0.2 seconds and the run ends in half a second. The stage-three run
  is tested at its own speed.
- **Numbers that depend on the run.** An invoice's number depends on how many invoices
  were made before, so the invoice tests check the start of the line, and the runner test
  takes the number out before it compares. The publisher's date is today's, so its test
  builds the expected lines from `date.today()`.

## Run it with

```bash
cd "Design Patterns with Python"

# all 52
uv run pytest tests/observer

# one module
uv run pytest tests/observer/test_price_solution.py

# one test
uv run pytest -k test_stage_three_misses_the_spike
```
