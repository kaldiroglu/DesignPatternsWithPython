*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Adapter — worked solutions to the homework

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Three problems. Between them they cover the differences that the `electricity` and `gof`
examples do not. Try them before you read them. Each module has a run and tests in
`tests/adapter/test_homework.py`.

| Module | The difference | What the code settles |
|---|---|---|
| `payments` | names, data and errors | Only one of the three is about method names |
| `iteration` | the way of walking, and an operation the adaptee cannot do | `remove` has nothing to map onto |
| `telemetry` | many adaptees, one adapter | GoF's pluggable adapter, technique (c) |

## 1 · `payments`

![Payments](uml/Adapter%20-%20Payments%20(Homework)%20-%20Class%20Diagram.png)

A gateway from 2004: whole cents, status codes, and a list passed in to receive the result.
Three differences must be handled, and only the first is renaming:

1. Names: `submit_txn` becomes `charge`.
2. Data: a `Decimal` amount in lira becomes whole cents. The rounding rule, half up, is a
   decision; `to_cents` makes it once.
3. Errors: status codes become a `PaymentDeclinedError`, a subclass of `RuntimeError` with
   the gateway's `provider_code`.

The third carries the risk, and the riskiest line is the last case in `describe`. A code
the adapter has never seen must still be a failure. If the adapter translates only the
codes it knows, a declined payment becomes a delivered order. A test gives the adapter a
gateway that returns code 99.

## 2 · `iteration`

![Iteration](uml/Adapter%20-%20Iteration%20(Homework)%20-%20Class%20Diagram.png)

A cursor from an old collection library: ask `has_more_elements`, then call
`next_element`. The target is the iterator protocol itself. `CursorIteratorAdapter` maps the
cursor's two methods onto one, `__next__`, so a `for` loop, `list()` and `zip()` all read
the cursor.

When no items remain, `__next__` raises `StopIteration`, not the cursor's `IndexError`. The
target's rules win, and that is half of what an adapter is for.

Code that walks a collection sometimes removes the item it is on, and a cursor cannot
remove. `remove` raises `TypeError`, as Python does for an operation an object does not
support, with a message that says why. Doing nothing would be worse: the caller would
believe the item was removed. GoF consequence 1 (how much adapting does Adapter do?): "The
amount of work Adapter does depends on how similar the Target interface is to Adaptee's."

## 3 · `telemetry`

![Telemetry](uml/Adapter%20-%20Telemetry%20(Homework)%20-%20Class%20Diagram.png)

A Fahrenheit probe and a kelvin thermometer: different names, different units, and no
common base. The clear design is one adapter class for each, and another for the next
instrument.

`PluggableSensorAdapter` takes the narrow interface, a name and a reading in Celsius, as two
functions instead. One class adapts every instrument, and a third instrument is two
functions, not a new class. `PluggableSensorAdapter.of` writes the two conversions once.

What it costs: nothing names the adaptee any more, so no type check can show that the right
conversion went with the right instrument.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `hw-payments` | `payments.three_charges` | One charge that succeeds, and two that are declined |
| `hw-iteration` | `iteration.read_a_cursor` | The cursor read as an iterator, in a loop, and `remove` refused |
| `hw-telemetry` | `telemetry.two_instruments` | Two instruments on one dashboard, before and after they change |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/adapter/test_homework.py
uv run python -m dev.kaldiroglu.adapter hw-payments
uv run python -m dev.kaldiroglu.adapter hw-iteration
uv run python -m dev.kaldiroglu.adapter hw-telemetry
```
