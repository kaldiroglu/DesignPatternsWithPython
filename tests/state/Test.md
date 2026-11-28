*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Tests — State

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

87 pytest tests in eight test modules, in one flat folder. They check every figure and every
printed line of the State examples: the events of each order design, the second shipment
that starts at attempt 4 or at attempt 1, the order's state machine table, where each
design keeps its transitions, the three doors, GoF's TCP connection before and after the
pattern, the person, the homework, what each run prints, and that the runner starts every
run.

All 87 are **unit tests**: no network and no files written. Twenty start the runner in a
separate Python process, as a trainer does in class.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_order_problem.py` | 15 | Stage one has four boolean flags, sixteen combinations for five statuses; it works, and refunds a paid order. Stage two has one status and refuses what it does not allow; its four `match` statements have no wildcard case. Stage three sends the parcel back after the first shipment's three failures; counts the second shipment's failures as 4, 5 and 6 and never sends it back; keeps the tracking number and the count in the order, because one member serves every order; is fixed by a reset to 0; keeps the old tracking number after the shipment ends; its members' rules define their own methods. What the four problem runs print. |
| `test_order_solution.py` | 11 | The second shipment's failures are 1, 2 and 3, and the parcel goes back. A new shipment is `Shipped("TR-1", 0)`, and `MAX_ATTEMPTS` is 3. The happy path, cancelling with and without a refund, refusals that leave the state as it was. `Delivered` and `Cancelled` define no request. `OrderState` has exactly five subclasses, all frozen dataclasses, and only `Shipped` has fields. `Order` has no `match`, no `bool` and no shipment data. What the three solution runs print. |
| `test_state_machine.py` | 9 | The printed table. Six of its twenty-five cells have a next state. The order starts placed, and nothing leaves delivered or cancelled. The guard on `fail_delivery`. A refused `cancel`. `cancel` writes a refund only when paid. Stage two's `match` statements code the same machine. Each of stage two's methods is one column, with a case for every status; each state class is one row, defining exactly the events it allows. |
| `test_door.py` | 8 | The three doors print the same story. In `pattern1` the states change the door and hold the other state; the protocol has only the requests; no state stores a boolean; each door makes two state objects. In `pattern2` the manager's table decides, a request with no line keeps the state, the states hold nothing, and the door asks the manager. The door without the pattern has one boolean and two `if` statements. |
| `test_tcp_connection.py` | 9 | Both versions give the same log and state for all 125 runs of three requests. An established connection; a listening and a closed one. Before the pattern, five `match` statements over three states, and the established state appears in all five methods. `TCPState` is abstract only in `name`, and gives every request a default; `_change_state` has no public name. The states have empty `__slots__` and are shared. What the three gof runs print. |
| `test_person.py` | 3 | What the run prints. The person holds a state and does not inherit from the protocol, though a structural check accepts it. A greeting does not change the state. |
| `test_homework.py` | 12 | Three test classes. `TestAirConditioner` (4): the room and the target choose the state; off stays off; `running` is one function that no state defines; the run. `TestDocument` (4): a draft cannot be approved; the table has four lines; `Status` has no methods of this module; the run. `TestVendingMachine` (4): a sold-out machine returns the coin; one coin at a time; a refill; the run. |
| `test_runner.py` | 20 | With no name, the runner lists all 18 runs. Each of the 18 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **87** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results.

Five read source code. `printed.tidy_code_of` takes a class or a function and returns its
code without comments and docstrings:

- `test_matches_have_no_wildcard` counts `match self._status:` (four) and `case _` (none)
  in `SwitchingOrder`.
- `test_the_context_only_forwards` counts `match `, `bool`, `self.tracking_number` and
  `failed_attempts` in `Order` (none), and the line that passes `ship` to the state (one).
- `test_each_method_is_one_column` finds the methods of `SwitchingOrder` that hold a
  `match` and checks that each names every member of `Status`.
- `test_five_requests_three_states` counts five `match self._state:` in the connection
  without the pattern, and finds `ESTABLISHED` in each of its five methods.
- `test_the_problem_version` counts two `if ` in the door without the pattern.

The others inspect objects: `vars()` of an object or a class (which attributes an object
holds, which methods a class defines itself), `__subclasses__()`, `dataclasses.fields`,
`typing.get_protocol_members`, `__slots__` and `__abstractmethods__`.

On 2026-11-28 the checks that say something is absent were tried against a changed copy
of the code, and each failed as it should; the file was then put back and compared with
`cmp`: a `case _` in `SwitchingOrder.pay`; a `failed_attempts` attribute set in
`Order.pay`; a `match` in `Order.deliver`; a `pay` method in `Delivered` (two tests
failed, one at a time); a `running` method in `Idle`; an attribute in `pattern2.OpenDoor`;
a boolean set by `pattern1.ClosedDoor.close`; a method on `document.Status`; a
`TCPListen` without `__slots__`; a public `change_state` on the connection.

## How the tests are written

- **Exceptions.** A refused order request raises `RequestRefusedError`, a
  `RuntimeError`; a refused document action raises `ActionRefusedError`. The tests check
  the message too.
- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list. The door prints `True` and `False`, as Python does.
- **Events are tuples.** An order's `events` property and a connection's `log` are tuples,
  so a test compares them with a tuple and slices them by index.
- **Nested test classes.** `test_homework.py` groups its tests in three pytest classes.

## Run it with

```bash
cd "Design Patterns with Python"

# all 87
uv run pytest tests/state

# one module
uv run pytest tests/state/test_state_machine.py

# one test
uv run pytest -k test_enum_second_shipment_has_no_limit
```
