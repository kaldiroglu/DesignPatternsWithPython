*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Observer — a stock price and its readers

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main Observer example. A price feed has three readers: a chart, a ticker and an alert
that must fire whenever the price reaches 105. That is the promise of the story.

## The modules

| Module | What is in it |
|---|---|
| `common.py` | The three screens (`Chart`, `Ticker`, `PriceAlert`), the `PriceFeed` of stages two and three, and `screens()`, which prints what the screens show. |
| `direct.py` | Stage one: `DirectPriceFeed`, which calls every screen itself. |
| `polling.py` | Stage two: `PollingReaders`, a thread that polls the feed every second. |
| `change_only.py` | Stage three: `ChangeOnlyReaders`, a thread that polls ten times a second and acts only on a change, and the ten seconds of prices with the spike. |
| `solution.py` | The pattern: `PriceFeed`, `PriceListener`, `PriceChange` and the three screens as listeners. |

![The three designs without the pattern](uml/Observer%20-%20Price%20(Problem)%20-%20Class%20Diagram.png)

## The three designs without the pattern

| Stage | Class | What it gets right | What it costs |
|---|---|---|---|
| one | `direct.DirectPriceFeed` | No change is missed. | The feed knows every reader by class. |
| two | `polling.PollingReaders` | The feed knows nobody. | Readers are late, and most reads find nothing. |
| three | `change_only.ChangeOnlyReaders` | Polls often, works only on a change. | A change undone between two polls is never seen. |

**The readers are threads.** `PollingReaders` is a `threading.Thread`. It polls when it
starts, then waits on a `threading.Event` for one interval, and polls again, until `stop()`
sets the event. `ChangeOnlyReaders` is a `PollingReaders` with an interval of a tenth of a
second and its own `poll()`, which remembers the last price it saw.

**Every read is counted.** The feed's `price` is a property, and each read of it adds one
to `reads`. A stage-two poll reads the price three times, once for each screen. A
stage-three poll reads it once.

**Where stage three fails.** In ten seconds of polling, ten times a second, the readers make
100 reads. The price goes 100 → 102 → 106 → 100 → 103, and the step to 106 and back
happens between two polls. The chart shows 102, 100, 103, and the alert at 105 never fires.
`ten_seconds()` calls `poll()` itself, without the thread, so the spike always falls
between the same two polls.

## The pattern — `solution.py`

![The pattern](uml/Observer%20-%20Price%20(Solution)%20-%20Class%20Diagram.png)

| Class | GoF role | What it does |
|---|---|---|
| `PriceFeed` | Subject | Keeps its listeners, and tells them at the moment the price changes. |
| `PriceListener` | Observer | A protocol with one member, `__call__`. |
| `PriceChange` | the event | A frozen dataclass: symbol, old price, new price. |
| `Chart`, `Ticker`, `PriceAlert` | ConcreteObserver | Each has a `__call__` method and reacts in its own way. |

**A listener is anything that can be called with a `PriceChange`.** The three screens
have a `__call__` method, so `feed.subscribe(chart)` passes the chart itself. A plain
function or a lambda is a listener too, with no class at all. `PriceListener` gives that
idea a name: it is marked `@runtime_checkable`, so a test can check a screen or a function
with `isinstance`. No screen inherits from it.

**Setting the price tells the listeners.** `feed.price = 106` is a property setter. It
builds the `PriceChange`, sets the new price, and then calls every listener, so a listener
that reads `feed.price` sees the new price. An unchanged price tells nobody. The feed calls
a copy of its list, so a listener that unsubscribes while it is called does not change the
loop.

With listeners the chart shows 102, 106, 100, 103, and the alert fires.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `price-problem-stage-one` | `direct.stage_one` | The screens after each of four prices; the alert fires on 106 |
| `price-problem-stage-two` | `polling.stage_two` | The thread polls three times in 2.5 seconds: every screen after each poll, the same price twice, then the change |
| `price-problem-stage-three` | `change_only.stage_three` | The thread polls ten times a second: every screen after each of two changes, and only the changes reach the chart |
| `price-problem-fast-spike` | `change_only.fast_spike` | Every screen after each change it saw: three changes, no alert, then 100 reads |
| `price-listeners` | `solution.listeners` | The prices through the listeners, one of them a lambda |
| `price-two-ways` | `solution.two_ways` | The same prices through stage three and through listeners |

The stage-two run takes 2.5 seconds and the stage-three run 0.85 seconds, because their
threads wait in real time. Both functions take a `second` argument, the length of one
second, so a test can make them shorter.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/observer/test_price_problem.py tests/observer/test_price_solution.py

# the three designs without the pattern, one slide at a time
uv run python -m dev.kaldiroglu.observer price-problem-stage-one
uv run python -m dev.kaldiroglu.observer price-problem-stage-two
uv run python -m dev.kaldiroglu.observer price-problem-stage-three
uv run python -m dev.kaldiroglu.observer price-problem-fast-spike

# the pattern
uv run python -m dev.kaldiroglu.observer price-listeners
uv run python -m dev.kaldiroglu.observer price-two-ways
```
