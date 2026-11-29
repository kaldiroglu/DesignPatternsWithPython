*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Tests — Facade

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

71 pytest tests in five test modules, in one flat folder. They check every printed line
and every claim of the Facade examples: the notifications without the pattern and with it,
GoF's compiler, the logging facade, the homework, what each run prints, and that the
runner starts every run.

All 71 are **unit tests**: no network, and no file written. Twelve of them start the
runner in a separate Python process, as a trainer does in class. The folder runs in about
half a second.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_notification.py` | 15 | Without the facade the client holds one object of every subsystem class and takes each in its constructor, and it applies the do-not-disturb rule and the SMS limit itself, while `SMSService` sends a body one character too long. With the facade the client holds one object, the facade. One call reaches every channel; do-not-disturb skips Slack; a body over the SMS limit is a failed SMS in both solutions, and one at the limit is sent; a user with no contact details reaches nothing; a service that raises fails only its own channel. In `solution2` a caller chooses a subset, no `channels` means all of them, and a channel the user cannot receive on is skipped. The services module imports neither solution. What the three runs print, with a fixed clock. |
| `test_compiler.py` | 12 | The subsystem's public classes, read from its modules. One call gives the same code as the subsystem wired by hand; `Compiler` has one public method, whose generator may be left out; a client can still wire the subsystem itself for the RISC machine; the facade takes either generator and returns its stream; no subsystem module imports the `compiler` module; the plain client names no subsystem class; the node classes are private to the subsystem; the scanner's tokens; bad source raises `ValueError`. What the two runs print. |
| `test_logging_facade.py` | 15 | A record reaches the chosen engine with the logger's name; every logger made after the choice uses it; the engine decides which levels are on; `{}` places are filled in, and only for a level that is on; the guard keeps an expensive argument from being built; a new engine changes nothing in the calling code, and the caller names only the `Logger` protocol; a logger keeps the engine it was made with; the facade holds no level; the three engines have the protocol without inheriting it; the formatter; the standard engine's levels; the client imports only `logger_factory`. What the two runs print, the second on standard error, and that it leaves no handler behind. |
| `test_homework.py` | 15 | The checkout: the happy path, out of stock, a declined payment that releases the stock, a shipping failure that refunds and releases and sends no receipt, and a `place_order` whose hints name no checkout class but `OrderResult`. The reports: the same bytes from both facades, subsystem types in the hints of the leaky one only, and a report with a title and every row. The converter: six steps in order, one for each object it holds, a reverse order that no class refuses, the order rules, and a `convert` that takes two strings. What the three runs print. |
| `test_runner.py` | 14 | With no name, the runner lists all 10 runs. Each run name exits with status 0 and prints the same lines as its function, on standard output and on standard error. The time pattern the runner test removes matches every audit record. An unknown name exits with status 2. There are 10 runs, each a different function. |
| **Total** | **71** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results. They read the
syntax tree of a module for its imports, the type hints of a method, the objects an object
holds (`printed.held_by`), or the code of a function without its comments and docstrings
(`printed.tidy_code_of`).

- `test_the_subsystem_knows_nothing_about_the_facade` in `test_notification.py` proves that
  `services` imports neither `solution1` nor `solution2`.
- `test_with_the_facade_the_client_holds_one_object` proves that `solution1.Client` holds
  the facade and nothing else.
- `test_the_subsystem_knows_nothing_about_the_facade` in `test_compiler.py` proves that
  `parsing`, `program` and `generators` do not import `compiler`.
- `test_the_public_subsystem_classes` lists the public classes of `parsing`, `program` and
  `generators`, read from the modules.
- `test_the_plain_client_names_no_subsystem_class` proves that `compile_source` names no
  public class of the three subsystem modules.
- `test_the_client_imports_only_the_factory` proves that `application` imports
  `logger_factory` and nothing else.
- `test_the_facade_is_thin` proves that a `FacadeLogger` holds no `LogLevel`.
- `test_the_client_names_nothing_from_the_subsystem` proves that the hints of
  `CheckoutFacade.place_order` name no class of the checkout module but `OrderResult`.
- `test_only_one_is_a_facade` proves that no public method of `ReportFacade` names a
  subsystem type in its hints, and that one of `LeakyReportFacade` does.
- `test_the_caller_names_the_facade_and_nothing_else` proves that `VideoConverter.convert`
  takes two strings.

On 2026-11-29 each of these tests was tried against a changed copy of its module, and each
failed as it should, alone in the folder: `services` and `generators` were each given an
import of the facade's module under `if TYPE_CHECKING:`; `solution1.Client` a second
attribute, a `NotificationLogger`; `compile_source` the lines
`if isinstance(compiler, RiscCodeGenerator): pass`; `application` an import of `LogLevel`;
`FacadeLogger` a field `level: LogLevel = LogLevel.INFO`; `place_order` a parameter
`receipts: ReceiptService | None = None`; `ReportFacade` a method that takes a `QueryPlan`
and returns `ResultSetCursor | None`; and `convert` a parameter
`pipeline: Pipeline | None = None`. Later the same day `generators` was given one more
public class, which failed only `test_the_public_subsystem_classes`, and `Muxer.mux` was
made to refuse to run before `encode`, which failed only `test_a_wrong_order_is_not_refused`. Each file was
then put back and compared with `cmp`.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each run test
  compares the whole list.
- **A fixed clock.** The notification runs print the time of each audit record. Each run
  takes a `clock`, and the tests pass one that always gives the same moment. The runner
  test starts the runs with the real clock, so it replaces each time with one mark before
  it compares.
- **Standard error.** The `logging-rebind` run writes its record through the standard
  `logging` module to standard error. Its test reads it with pytest's `capsys`.
- **The engine is put back.** A test that chooses an engine with `use_engine` is followed
  by a fixture that chooses the default engine again, so no test depends on the order the
  tests run in.
- **Counted, not restated.** The number of subsystem classes the problem client holds is
  counted from the classes the `services` module defines, and the SMS limit is read from
  `SMS_LIMIT`.

## Run it with

```bash
cd "Design Patterns with Python"

# all 71
uv run pytest tests/facade

# one example
uv run pytest tests/facade/test_notification.py

# the runner
uv run pytest tests/facade/test_runner.py
```
