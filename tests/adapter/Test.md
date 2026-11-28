*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Tests — Adapter

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

78 pytest tests in four test modules, in one flat folder. They check every figure and every
printed line of the Adapter examples: the two designs without the pattern, the object,
class, two-way and pluggable adapters on the electricity example, GoF's drawing editor with
both forms of the adapter and a pluggable one, the homework, what each run prints, and that
the runner starts every run.

All 78 are **unit tests**: no network, no threads and no files written. Eighteen start the
runner in a separate Python process, as a trainer does in class. The folder runs in under
a second.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_electricity.py` | 29 | The designs without the pattern: `set_us_power_source` is not a member of the `Appliance` protocol but is on `problem1`'s class; `problem2`'s class name says both sides; it inherits the domain's appliance and, of the attributes it adds, exactly one holds a power source, the American one. The object adapter runs an unchanged appliance on an American source. Both object adapters keep the meaning: "on" twice is one push. The second adapter has `_check` and `_regulate_voltage`, and runs them once, when it is made. The class adapter's bases are the adaptee and the target, it adds no attribute and holds no adaptee, it is a `USPowerSource`, and it keeps the meaning through the inherited `is_live`; the object adapter is not a `USPowerSource`. The two-way adapter passes `isinstance` for both protocols and works in both directions. The pluggable adapters: technique (c) holds three attributes, has no method that names a socket, its code names no socket, and it keeps two operations right on one toggle; technique (a) cannot be made without its subclasses, which are one per socket; technique (b) holds only its delivery. What the twelve electricity runs print. |
| `test_drawing_editor.py` | 11 | The object adapter's box and `is_empty`; an editor that holds shapes treats a line and an adapted text view the same way; `is_empty` comes from the adaptee. The class adapter's bases are `TextView` and `Shape`, it adds no attribute, it inherits `is_empty` without writing it, and it is a `TextView`; the object adapter is not. With the bases the other way round, `is_empty` returns `None`. Both forms give the same box. The pluggable adapter adapts a circle and holds no circle, and its code names neither adaptee. What the two gof runs print. |
| `test_homework.py` | 19 | Payments: a charge returns the gateway's reference; lira become cents, rounded half up; a status code becomes a `PaymentDeclinedError` with the code; an unknown customer is declined; an unknown code is still a failure; refunds go through the same translation. Iteration: `__next__` gives every item, then raises `StopIteration`; a `for` loop, `list()` and `zip()` read the cursor; running off the end raises `StopIteration`, not the cursor's `IndexError`; `remove` raises `TypeError`; the adapter is an iterator and the cursor is not. Telemetry: Fahrenheit and kelvin become Celsius; a later reading shows through; two unrelated instruments read the same way; the adapter holds two functions and no instrument. What the three homework runs print. |
| `test_runner.py` | 19 | With no name, the runner lists all 17 runs. Each of the 17 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **78** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results. Each reads code
with `printed.tidy_code_of`, which leaves out comments and docstrings.

- `test_the_parameterized_adapter_code_names_no_socket` proves that the code of
  `PluggablePowerAdapter` contains no `PowerSource`, `push_switch`, `flip_toggle` or
  `hakuna_matata`.
- `test_the_pluggable_adapter_code_names_no_adaptee` proves that the code of
  `PluggableShapeAdapter` contains no `Circle` and no `TextView`.

On 2026-11-29 each test was tried against a changed copy of its module, and each failed as
it should, alone in the folder: `PluggablePowerAdapter.turn_on` was given the line
`if isinstance(self._on_turn_on, USPowerSource): pass`, and `PluggableShapeAdapter.is_empty`
the line `if isinstance(self._description, Circle): return False`. Each file was then put
back and compared with `cmp`.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list.
- **Counted from the objects.** "Holds no adaptee", "holds no circle" and "holds no
  instrument" are checked with `printed.held_by`, which returns what an object's attributes
  refer to.
- **Protocols, not names.** Whether an object is a `TurkishPowerSource`, a `USPowerSource`
  or an iterator is checked with `isinstance`, against protocols marked
  `@runtime_checkable` and against `collections.abc.Iterator`.

## Run it with

```bash
cd "Design Patterns with Python"

# all 78
uv run pytest tests/adapter

# one module
uv run pytest tests/adapter/test_electricity.py

# one test
uv run pytest -k test_the_two_way_adapter_is_both
```
