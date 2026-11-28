*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Tests — Command

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

116 pytest tests in eight test modules, in one flat folder. They check every figure and
every printed line of the Command examples: the balances, the journals, what each run
prints, and that the runner starts every run.

All 116 are **unit tests**: no network and no files written. Fourteen check the code itself
(see "Tests that check the code" below). Twenty-four start the runner in a separate Python
process, as a trainer does in class.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_account_problem.py` | 13 | Stage one: one undo works, a second does nothing (1500.00), and two of four attributes are bookkeeping. Stage two: undo, redo and the journal; eight public members, three of them banking; two `match` statements with one `case Kind.` per member in each. Stage three: the account is back to four members; the teller has the two `match` statements. The problem with stage three: one undo after a transfer leaves Deniz at 700.00 and Emre at 0.00, and 300.00 are lost; `transfer` calls `withdraw` and `deposit` once each and records nothing itself. What the three stage runs print. |
| `test_account_solution.py` | 12 | One undo takes back the whole transfer, with one journal line. Undo, redo, `can_undo` and `can_redo`. A close-out of 750.00 is undone. A failed withdrawal is not recorded, and a transfer that cannot be paid changes nothing. `Teller` has no `match`, no `case`, no `isinstance` and no operation name. A new operation written in the test inherits from nothing and is undone like the rest. Standing orders: 3 wait, the night run leaves Deniz at 500.00 and Savings at 105.00, and the next morning's undo leaves Savings at 100.00. `execute` and `undo` take no arguments, and the protocol has three members. What the three solution runs print. |
| `test_account_functions.py` | 7 | The three runs made of functions print the same lines as the runs made of classes. Each function-made transaction writes the same journal line as its class. The close-out gives back 750.00. A failed transfer changes nothing and is not recorded. Undo and redo. |
| `test_menu.py` | 19 | Before the pattern: `problem.py` imports `Application` and `Document`; the three labels work; a misspelled label raises `ValueError` on its first click. After it: `toolkit.py` imports nothing from `common`, and `MenuItem`, `Menu` and `Command` name no receiver; `MenuItem` has no `match` and no `"Paste"`; the protocol has one member, `execute`, with no arguments. Paste, open, a cancelled open, a macro of three, a removed command, `SimpleCommand(document, Document.paste)`, a command replaced on a menu item, and a menu that refuses a label. What the five gof runs print. |
| `test_lender.py` | 15 | Four test classes, one per step: `TestProblem1` (3), `TestProblem2` (4), `TestPattern` (5), `TestFunctions` (3). The type hints of each `lend` method, a class written in the test accepted as a borrower or a command, the tax office ignoring the amount, and what each run prints. |
| `test_air_conditioner.py` | 15 | Two test classes. `TestCommandSwitch` (12): turning on cools, heats, or starts only the fan; on twice and off twice; turning off; the room keeps its temperature; the heater and cooler need power; each goes only one way; each command forwards; `execute` takes no argument; `undo` and `redo` do nothing yet; the lines of the `ac` run. `TestFunctionSwitch` (3): the switch holds four bound methods and no `Command`; the same lines as the command switch; turning on cools. |
| `test_homework.py` | 10 | Three test classes. `TestRemote` (4): a channel button remembers the channel before; a volume press at the top undoes nothing; each press makes a new command, and an unknown button raises `ValueError`; the run's lines. `TestKitchen` (3): two equal tickets are two orders; the rail cooks the oldest ticket once; the run's lines. `TestMacro` (3): `on` makes a copy aimed at another editor; only commands run while recording are kept; the run's lines. |
| `test_runner.py` | 25 | With no name, the runner lists all 23 runs. Each of the 23 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **116** | |

## Tests that check the code

Fourteen tests check a claim about the code itself, not about its results.

Seven read source code. `printed.code_of` and `printed.tidy_code_of` take a class or a method
and return its code without comments and docstrings:

- `test_every_operation_is_three_edits` counts `match ` (2) and `case Kind.` (two per
  member of `Kind`) in `HistoryAccount`.
- `test_the_switches_moved` counts the same in the stage-three `Teller`.
- `test_the_transfer_reuses_and_records_twice` reads `Teller.transfer`: one
  `self.withdraw(`, one `self.deposit(`, no `_record(`.
- `test_no_branch_in_the_invoker` checks that the solution's `Teller` has no `match `, no
  `case `, no `isinstance`, and none of `Deposit`, `Withdraw`, `Transfer`, `CloseOut`.
- `test_the_solution_menu_item_has_no_match` checks that the toolkit's `MenuItem` has no
  `match ` and no `"Paste"`.
- `test_the_toolkit_imports_nothing_from_the_application` reads the imports of
  `toolkit.py` from its syntax tree (`ast`), not from its text, and checks that `MenuItem`,
  `Menu` and `Command` do not name `Application`, `Document` or `Clipboard`.
  `test_the_problem_menu_item_imports_the_application` reads `problem.py` the same way.

Seven inspect objects and signatures:

- `test_the_account_carries_bookkeeping` reads the attributes of a `OneStepAccount`
  (`vars`).
- `test_a_family_of_helper_methods` and `test_the_teller_works` read the public members of
  a `HistoryAccount` and an `Account` (`dir`, without names that start with `_`).
- `test_the_request_is_complete`, `test_command_has_one_method_with_no_arguments` and
  `test_a_command_is_complete` read the protocol's signatures (`inspect.signature`) and
  members (`typing.get_protocol_members`).
- `test_four_functions` reads the attributes of the switch made of functions: four bound
  methods of `AirConditioner`, three with one parameter and one with none.

On 2026-11-28 each of these checks except `test_the_problem_menu_item_imports_the_application`,
which checks that something is there, was tried against a changed copy of the code, and
each failed as it should: an `isinstance` call in the solution's `Teller`; a `match` in it; the
name `Deposit` in it; a missing case in `HistoryAccount.undo`; a third `match` in
`HistoryAccount`; a missing case in the stage-three `Teller.undo`; a `_record` call in
`transfer`; a third bookkeeping attribute in `OneStepAccount`; a ninth public member in
`HistoryAccount`; an import of `Clipboard` in `toolkit.py`; the name `Document` in
`MenuItem`; a `match` with a `"Paste"` case in `MenuItem`; a fifth attribute in the switch
made of functions; an argument to `Transaction.execute`; a second member in the toolkit's
`Command`; an argument to the air conditioner's `Command.execute`; an `undo` method on
`Account`.

## How the tests are written

- **New classes inherit from nothing.** A new operation (`MonthlyFee`), a new borrower and
  a new command (`Recorder`) are small classes defined inside the test. The Command types
  are protocols, so each test checks with `isinstance` that the new class is accepted.
- **Commands for the menu tests.** `Note` is a dataclass in `test_menu.py` that writes a
  word in a list when it runs, so a test can see the order in which commands ran.
- **Type hints instead of `None` checks.** No class checks for `None` when the type hint
  already says the value is required. `test_the_command_is_a_field` reads the hint of
  `MenuItem.command` (`Command`), and `test_lender.py` reads the hints of each `lend`
  method (`typing.get_type_hints`). `typing.is_protocol` tells the class `Borrower` from
  the protocol `Borrower`.
- **Exceptions.** A withdrawal larger than the balance raises `InsufficientFundsError`.
  A label a menu does not have, and a button with nothing assigned, raise `ValueError`.
  Four tests also check the message.
- **Same output, two ways.** The runs made of functions are compared with the runs made of
  classes, line for line, so each pair is checked against the other as well as against the
  lines written in the tests.
- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list. An empty string in the list is an empty line, as the air
  conditioner prints them.
- **Nested test classes.** `test_lender.py`, `test_air_conditioner.py` and
  `test_homework.py` group their tests in pytest classes.

## Run it with

```bash
cd "Design Patterns with Python"

# all 116
uv run pytest tests/command

# one module
uv run pytest tests/command/test_menu.py

# one test
uv run pytest -k test_the_reversal
```
