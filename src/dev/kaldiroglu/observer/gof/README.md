*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Observer — GoF's own example

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 293-303. A timer keeps the time, and clocks show it.

![GoF's clock timer](uml/Observer%20-%20Clock%20Timer%20(GoF)%20-%20Class%20Diagram.png)

## The modules

| Module | What is in it |
|---|---|
| `problem.py` | `ClockTimer` before the pattern: it draws both clocks itself on every tick. |
| `solution.py` | GoF's design: `Subject`, `Observer`, `ClockTimer`, `DigitalClock` and `AnalogClock`. |

## Before the pattern — `problem.py`

The timer draws both clocks on every tick. A third clock is an edit to the timer, and a
clock cannot be closed while the timer runs.

## After it — `solution.py`

| Class | GoF role | What it does |
|---|---|---|
| `Subject` | Subject | A base class that keeps the observers: `attach`, `detach`, `notify`, and `observer_count`. |
| `Observer` | Observer | A protocol with one method, `update(changed)`. |
| `ClockTimer` | ConcreteSubject | Inherits from `Subject`. Ticks and notifies; knows nothing about clocks. |
| `DigitalClock`, `AnalogClock` | ConcreteObserver | Attach themselves when made, pull the time from the timer, and detach when closed. |

**The subject is a base class.** In GoF, `ClockTimer` inherits the list of observers and
`Notify` from `Subject`. Here too: `ClockTimer` has only the time and `tick()`, and calls
`self.notify()` after each tick.

**The observer is a protocol.** A clock does not inherit from `Observer`; it only needs an
`update(changed)` method. `update` gets the subject that changed, so an observer of several
subjects can tell them apart: GoF implementation issue 2 (observing more than one subject).

**The pull model.** The timer passes only itself. Each clock then reads `hour`, `minute`
and `second` from the timer, which are properties. This is GoF implementation issue 6
(avoiding observer-specific update protocols: the push and pull models).

**A closed clock detaches.** `close()` takes the clock off the timer's list, so the timer
never holds a closed clock. GoF implementation issue 4 (dangling references to deleted
subjects) is the other side of the same rule.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `gof-problem` | `problem.two_ticks` | Two ticks of both clocks, drawn by the timer |
| `gof-solution` | `solution.three_ticks` | Two observers, three ticks with the analog clock closed after two, and one observer left |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/observer/test_clock_timer.py
uv run python -m dev.kaldiroglu.observer gof-problem
uv run python -m dev.kaldiroglu.observer gof-solution
```
