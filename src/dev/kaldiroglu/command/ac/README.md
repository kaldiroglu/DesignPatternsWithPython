*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Command — the air conditioner switch

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A wall switch with four buttons (on, off, heat, cool) drives an air conditioner through
four commands.

![The air conditioner](uml/Command%20-%20Air%20Conditioner%20-%20Class%20Diagram.png)

## The modules

| Module | What is in it |
|---|---|
| `domain.py` | `Temperature`, a frozen dataclass that compares by degrees, and `AirConditioner`, the Receiver. |
| `solution.py` | The `Command` protocol, the four command classes, `ACSwitch` and `Person`. |
| `functions.py` | An `ACSwitch` that holds four bound methods instead of making commands. |

| Class | Participant |
|---|---|
| `Person` | Client |
| `ACSwitch` | Invoker: each press makes one command and runs it |
| `Command` | Command: `execute()`, `undo()`, `redo()` |
| `TurnOnCommand`, `TurnOffCommand`, `HeatCommand`, `CoolCommand` | ConcreteCommand, each a frozen dataclass |
| `AirConditioner` | Receiver |
| `Temperature` | the value a command holds |

**Left open on purpose.** `undo()` and `redo()` are declared and not yet written. Each
command holds the air conditioner and the temperature it asks for, not the temperature it
replaced, which undo would need. Writing them is an exercise. `AirConditioner.turn_off()`
keeps the room's temperature, so turning it back on at the same temperature starts only
the fan.

## The version made of functions — `functions.py`

`functions.ACSwitch` holds each request as a bound method of the air conditioner:
`ac.turn_on`, `ac.turn_off`, `ac.turn_on_heater` and `ac.turn_on_cooler`. The four command
classes are gone. `Command` has three methods, so one function cannot be a command, and the
switch made of functions has no `undo` and `redo`. In this example they are empty anyway.
The `ac-functions` run makes the same presses as the `ac` run and prints the same lines. A
request that must be undone still needs a class.

## Tests

`tests/command/test_air_conditioner.py` has two test classes. `TestCommandSwitch` has 12
tests. They check what the switch and the air conditioner print: the fan, the heater or the
cooler when it is turned on; the warnings when it is already on or off, or off when the
heater or cooler is asked for; that the cooler only cools and the heater only heats; that
each command passes its request to the air conditioner; that `execute` takes no argument;
that turning off keeps the room temperature; that `undo` and `redo` do nothing yet; and the
lines of the `ac` run. `TestFunctionSwitch` has 3 tests for the switch made of functions.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/command/test_air_conditioner.py

uv run python -m dev.kaldiroglu.command ac          # solution.one_day
uv run python -m dev.kaldiroglu.command ac-functions   # functions.one_day
```
