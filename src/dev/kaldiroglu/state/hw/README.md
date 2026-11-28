*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# State — the homework solutions

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Worked solutions for the three State homework problems, one module each.

## Homework 1: an air conditioner — `air_conditioner.py`

The homework asks: an air conditioner is off, idle, cooling or heating. Where does the
"which state now?" rule live?

In one function, `running(ac)`. Every running state uses the same rule: cooling if the room
is warmer than the target, heating if colder, idle if equal. So it is written once, and
`AcState.changed` calls it when the room or the target changes. When the air conditioner
is off, a new target is kept and nothing runs.

| Name | Role |
|---|---|
| `AirConditioner` | Context: the target, the room temperature, and the current state. Setting `ac.target` or `ac.room` may change the state. |
| `AcState` | State: the defaults, and `changed`, which calls `running` |
| `Off`, `Idle`, `Cooling`, `Heating` | ConcreteState. One shared object each: `OFF`, `IDLE`, `COOLING`, `HEATING`. |
| `warm_room` | The run: on in a warm room, the room cools, a higher target, then off |

![The air conditioner](uml/State%20-%20Air%20Conditioner%20(Homework)%20-%20Class%20Diagram.png)

## Homework 2: a document workflow in a table — `document.py`

The homework asks: a document is a draft, in review, published or archived. Should each
status be a class?

No. The statuses have no behavior of their own, so a central table from a status and an
action to the next status is enough. This is GoF implementation issue 2 (a table-based
alternative). A new rule is one line in `Workflow`. The cost: a status that needs its own
behavior or data does not fit a table.

| Name | Role |
|---|---|
| `Document` | Context: asks the workflow for its next status, and raises `ActionRefusedError` for what the table does not allow |
| `Workflow` | The table: a `dict` with four allowed transitions |
| `Status` | The four statuses, as names only |
| `Action` | Submit, approve, reject, archive |
| `review` | The run: refuses to approve a draft, then takes a document to archived |

![The document workflow](uml/State%20-%20Document%20Workflow%20(Homework)%20-%20Class%20Diagram.png)

## Homework 3: a vending machine — `vending.py`

The homework asks: a machine waits for a coin, has a coin, or is sold out. What happens to
a coin put into a sold-out machine?

It is returned at once: the sold-out state never takes it. A second coin is returned too,
and a refill makes a sold-out machine wait for a coin again.

| Name | Role |
|---|---|
| `VendingMachine` | Context: the stock and the current state |
| `VendingState` | State: an abstract base class; `refilled` does nothing by default |
| `WaitingForCoin`, `HasCoin`, `SoldOut` | ConcreteState |
| `one_drink` | The run: sells the only drink, returns the next coin, refills |

![The vending machine](uml/State%20-%20Vending%20Machine%20(Homework)%20-%20Class%20Diagram.png)

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/state/test_homework.py
uv run python -m dev.kaldiroglu.state hw-airconditioner
uv run python -m dev.kaldiroglu.state hw-document
uv run python -m dev.kaldiroglu.state hw-vending
```
