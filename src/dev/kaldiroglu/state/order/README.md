*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# State — an online order

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main State example. An order is placed, paid, shipped, delivered or cancelled, and
what it may do depends on which. A courier gets three delivery attempts. After three
failures the parcel goes back to the warehouse and can be shipped again, with three new
attempts. That is the promise of the story.

## The modules

| Module | What is in it |
|---|---|
| `common.py` | `RequestRefusedError`, which every design raises for a refused request, and `listed()`, which prints events as `[a, b, c]`. |
| `flags.py` | Stage one: `FlagOrder`, whose status is four boolean flags. |
| `switching.py` | Stage two: `Status` and `SwitchingOrder`, with a `match` on the status in every method. |
| `enum_states.py` | Stage three: `OrderStatus`, an enum whose members hold their rules, and `EnumOrder`. |
| `solution.py` | The pattern: `Order`, `OrderState` and the five states. |
| `transition_table.py` | The order's state machine as a table, read from the states. |

Each order has an `events` property: a tuple of what happened to it, oldest first.

![The three designs without the pattern](uml/State%20-%20Order%20(Problem)%20-%20Class%20Diagram.png)

## The three designs without the pattern

| Stage | Classes | What it gets right | What it costs |
|---|---|---|---|
| one | `flags.FlagOrder` | Simple | Four flags make sixteen combinations; five are real statuses. |
| two | `switching.SwitchingOrder`, `switching.Status` | Exactly one status; no `match` has a wildcard case. | Each status's rules are spread over every method. |
| three | `enum_states.EnumOrder`, `OrderStatus` | Each status's rules in one class. | A member cannot hold one order's data. |

**How stage three is written.** An enum member cannot have its own method bodies. So the
value of each member is an object that holds the rules of that status: `PlacedRules`,
`PaidRules`, `ShippedRules`, and `StatusRules` for the two end states, which refuse
everything. `OrderStatus.pay()` passes the request to `self.value`. Each rule returns the
next member, so the transitions are in the statuses.

**Where stage three fails.** A member, and its rules object, is one object shared by every
order. It cannot hold one shipment's data. So the tracking number and the failed-attempt
count live in `EnumOrder`. Shipping again does not reset the count, so the second
shipment's first failure is attempt 4. The check is `== 3`, so the parcel never goes back
again: the courier has no limit.

## The pattern — `solution.py`

![The pattern](uml/State%20-%20Order%20(Solution)%20-%20Class%20Diagram.png)

| Class | GoF role | What it does |
|---|---|---|
| `Order` | Context | Passes each request to its state, and keeps the state it gets back. |
| `OrderState` | State | A base class. Every request is refused by default, with `RequestRefusedError`. |
| `Placed`, `Paid`, `Shipped`, `Delivered`, `Cancelled` | ConcreteState | Frozen dataclasses. Each defines only the requests it allows, and returns the next state. `Shipped` holds its tracking number and its failed attempts. |

**Each state is one class with its own data.** A new shipment is a new
`Shipped(tracking_number, 0)`, so its count starts at zero. Nothing has to remember to
reset it, and when the shipment ends, its data ends with it.

**Who decides the next state.** The states do: each request returns the next state. This
is GoF implementation issue 1 (who defines the state transitions?).

**Why a base class and not a protocol.** The states inherit the refusals. A state defines
only the requests it allows, so `Delivered` and `Cancelled` define none. With a protocol,
every state would have to write all five requests.

**The five states are all there are.** Python does not close a class to new subclasses. A
test checks that `OrderState` has exactly these five subclasses.

## The order as a finite state machine

The order's life is a finite state machine: five states, a start state (placed), two end
states (delivered, cancelled), five events, and the transitions between them. One
transition has a guard: `fail_delivery` sends a shipped order back to paid only on the
third attempt. `transition_table.py` prints the machine as a table, a row per state and a
column per event. A dash means the state refuses the event. No cell is written by hand:
each cell puts a new order into the row's state, sends the column's event, and reads the
state that comes back.

The designs keep that table in different places. In stage two, each method of
`SwitchingOrder` is one column: one event, with a case for every status. In the pattern,
each state class is one row: one state, defining the events it allows.

## One run per slide

The runner is `python -m dev.kaldiroglu.state <run-name>`.

| Run name | Function | What it prints |
|---|---|---|
| `order-problem-stage-one` | `flags.stage_one` | A flags order paid, shipped and delivered |
| `order-problem-stage-two` | `switching.stage_two` | The `match` refuses to cancel a shipped order |
| `order-problem-stage-three` | `enum_states.stage_three` | Three failures and the parcel back at the warehouse, then attempts 4 to 8 |
| `order-problem-second-shipment` | `enum_states.second_shipment` | The second shipment's failures counted as 4 to 8 |
| `order-second-shipment` | `solution.second_shipment` | The second shipment's first failure: attempt 4 with the enum, attempt 1 with the states |
| `order-side-by-side` | `solution.side_by_side` | The second shipment with both designs: still shipped, or back to the warehouse |
| `order-refused-request` | `solution.refused_request` | A shipped order refuses to cancel |
| `order-transition-table` | `transition_table.transition_table` | The order's state machine as a table |

`enum_states.back_from_the_first_shipment()` builds the order after its first shipment,
which the two stage-three runs share.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/state/test_order_problem.py tests/state/test_order_solution.py tests/state/test_state_machine.py

# the three designs, one slide at a time
uv run python -m dev.kaldiroglu.state order-problem-stage-one
uv run python -m dev.kaldiroglu.state order-problem-stage-two
uv run python -m dev.kaldiroglu.state order-problem-stage-three
uv run python -m dev.kaldiroglu.state order-problem-second-shipment

# the pattern
uv run python -m dev.kaldiroglu.state order-second-shipment
uv run python -m dev.kaldiroglu.state order-side-by-side
uv run python -m dev.kaldiroglu.state order-refused-request
uv run python -m dev.kaldiroglu.state order-transition-table
```
