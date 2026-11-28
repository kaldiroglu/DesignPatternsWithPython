*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# State — a door, and who changes its state

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A door is open or closed. Opening an open door, or closing a closed one, prints a message
and changes nothing. All three versions start closed and print the same story.

The door is too small to need the pattern: two states and one `if` in each method are clear
code. It is here to show the main design decision of the State pattern: who changes the
state.

![The three doors](uml/State%20-%20Door%20-%20Class%20Diagram.png)

## The modules

| Module | Who changes the state |
|---|---|
| `common.py` | Nobody: it holds `story()`, which every run calls, and the `Openable` protocol it needs. |
| `problem.py` | Nobody: `Door` is a dataclass with one boolean, `is_open`, and an `if` in each method. |
| `pattern1.py` | The states. Each state knows the other one and tells the door to change. |
| `pattern2.py` | A central `DoorStateManager`. The door passes each request to its state, which does the work, then asks the manager `next(state, request)`. The states know no other state. |

In `pattern1` the transitions are spread over the states. `Door` makes its own two state
objects and wires them: each `WiredState` holds the door and both states.

In `pattern2` the transitions are in one table, a `dict` from a state and a request to the
next state. A request with no line in the table keeps the state. A new state or a new
request is new lines in the table, and the existing states do not change.

| Class | GoF role |
|---|---|
| `Door` (both patterns) | Context |
| `DoorState` | State: a protocol with `open()`, `close()` and the property `is_open` |
| `OpenDoor`, `ClosedDoor` | ConcreteState |

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `door-problem` | `problem.open_and_close` | The story, with a boolean |
| `door-pattern1` | `pattern1.open_and_close` | The same story; the states change the door |
| `door-pattern2` | `pattern2.open_and_close` | The same story; the manager's table changes it |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/state/test_door.py
uv run python -m dev.kaldiroglu.state door-problem
uv run python -m dev.kaldiroglu.state door-pattern1
uv run python -m dev.kaldiroglu.state door-pattern2
```
