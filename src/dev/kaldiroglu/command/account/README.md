*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Command — the teller's Undo button

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main Command example. A bank's teller screen gets an Undo button, the auditors want the
day's journal, and the account should go on doing banking and nothing else.

## The modules

| Module | What is in it |
|---|---|
| `domain.py` | `Money`, `Account` and `InsufficientFundsError`. `Account` is the Receiver, and it never learns that it can be undone. |
| `last_move.py` | Stage one: `OneStepAccount`, which remembers its last move. |
| `history.py` | Stage two: `HistoryAccount`, which keeps a history, and `Kind`, the names of the operations. |
| `teller.py` | Stage three: `Teller`, which keeps the history for any account and matches on a `Kind` to undo. |
| `solution.py` | The pattern: the `Transaction` protocol, `Deposit`, `Withdraw`, `CloseOut`, `Transfer`, and the `Teller` that performs them. |
| `standing_orders.py` | `StandingOrders`: transactions made in the morning and run at night. |
| `functions.py` | The same four transactions, built from functions instead of classes. |

`Money` holds a `Decimal` to two places, rounded half up, and reads as arithmetic:
`balance + amount`, `balance < amount`. `Money()` is zero.

![The three designs without the pattern](uml/Command%20-%20Account%20(Problem)%20-%20Class%20Diagram.png)

## The three designs without the pattern

Each is better than the one before, and each one undoes correctly for the case it was
built for.

| Stage | Class | What it gets right | What it costs |
|---|---|---|---|
| one | `last_move.OneStepAccount` | One undo, in a few lines | One step only; two of its four attributes are bookkeeping |
| two | `history.HistoryAccount` | Undo, redo and a journal | Eight public members, three of them banking; each operation lives in three places |
| three | `teller.Teller` and `domain.Account` | The account is clean again | The teller matches on a `Kind` to undo and to redo |

**The problem with stage three.** The bank adds transfers, and `Teller.transfer` reuses
`withdraw` and `deposit`. That is what a good developer should do. It records two
entries. The teller presses Undo once and gets back the deposit only: 300 lira leave
Deniz's account and arrive nowhere. The design recorded the parts of a request and lost the
whole, because the request was never an object it could hold.

## The solution

![The pattern](uml/Command%20-%20Account%20(Solution)%20-%20Class%20Diagram.png)

| Class | Role | What it does |
|---|---|---|
| `Transaction` | Command | A protocol: `execute()`, `undo()` and a `description` property. `execute` takes no arguments, because the request is complete when it is made. |
| `Deposit`, `Withdraw` | ConcreteCommand | Frozen dataclasses. Each binds an account to an action and knows its own opposite. |
| `CloseOut` | ConcreteCommand | Pays out the whole balance. It remembers what it took in its `taken` field, because the request had no amount. It is the one transaction that is not frozen. |
| `Transfer` | ConcreteCommand, a MacroCommand | A withdrawal and a deposit, run all or nothing, undone together in reverse. |
| `Teller` | Invoker | Performs, keeps, undoes and redoes. It names no operation. |
| `StandingOrders` | — | Requests made in the morning and run at night: the "queue requests" half of GoF's intent. `len(orders)` is how many wait. |

A test removes the comments and docstrings from `Teller` and checks that it has no `match`,
no `case`, no `isinstance` and no operation name.

## The version made of functions — `functions.py`

`Transaction` has three members, so one function cannot be a transaction.
`FunctionTransaction` is a frozen dataclass that holds one function for each, and
`deposit`, `withdraw`, `transfer` and `close_out` are module functions that build the four
transactions. The `Teller` and the `StandingOrders` cannot tell the difference.

- A deposit, a withdrawal and a transfer are easy: each undo is the opposite operation.
  `functools.partial(account.deposit, amount)` is a whole `execute`.
- A close-out is not easy. It must remember how much it took. Its inner functions share one
  variable, `taken`, through a closure, and `execute` changes it with `nonlocal`. That
  variable is the state that `solution.CloseOut` keeps in a field. A request that must be
  undone needs to remember something, and a class is the clear place to keep it.
- The description is a function too, because a close-out knows what it paid only after it
  has run.

## One run per slide

The runner is `python -m dev.kaldiroglu.command <run-name>`.

| Run name | Function | What it prints |
|---|---|---|
| `account-problem-stage-one` | `last_move.stage_one` | Two undos leave 1500.00: the second undo did nothing |
| `account-problem-stage-two` | `history.stage_two` | Both steps undone, and the journal |
| `account-problem-transfer-undo` | `teller.transfer_undo` | One undo after a transfer: Deniz 700.00, Emre 0.00 |
| `account-transfer` | `solution.transfer_and_undo` | One undo takes back the whole transfer: Deniz 1000.00, Emre 0.00 |
| `account-close-out` | `solution.close_out_and_undo` | Close out 750.00, undo, and 750.00 come back |
| `account-standing-orders` | `standing_orders.run_standing_orders` | Three orders wait until the night run; the last one is undone next morning |
| `account-functions-transfer` | `functions.transfer_and_undo` | The same lines as `account-transfer` |
| `account-functions-close-out` | `functions.close_out_and_undo` | The same lines as `account-close-out` |
| `account-functions-standing-orders` | `functions.run_standing_orders` | The same lines as `account-standing-orders` |

## Numbers on the slides

Every figure is asserted in `tests/command/test_account_problem.py`,
`tests/command/test_account_solution.py` and `tests/command/test_account_functions.py`:

| Claim | Test |
|---|---|
| A second undo at stage one does nothing: 1500.00 | `test_only_one_step` |
| Eight public members at stage two, three of them banking | `test_a_family_of_helper_methods` |
| Two `match` statements, one case per kind in each | `test_every_operation_is_three_edits`, `test_the_switches_moved` |
| One undo after a transfer loses 300.00 | `test_the_reversal` |
| One undo takes back the whole transfer | `test_a_transfer_is_undone_as_one` |
| The teller names no operation | `test_no_branch_in_the_invoker` |
| A close-out of 750 gives back 750 | `test_close_out_remembers_what_it_took` |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/command/test_account_problem.py tests/command/test_account_solution.py \
              tests/command/test_account_functions.py

# the three designs and the problem, one slide at a time
uv run python -m dev.kaldiroglu.command account-problem-stage-one
uv run python -m dev.kaldiroglu.command account-problem-stage-two
uv run python -m dev.kaldiroglu.command account-problem-transfer-undo

# the pattern
uv run python -m dev.kaldiroglu.command account-transfer
uv run python -m dev.kaldiroglu.command account-close-out
uv run python -m dev.kaldiroglu.command account-standing-orders

# the same with functions
uv run python -m dev.kaldiroglu.command account-functions-transfer
uv run python -m dev.kaldiroglu.command account-functions-close-out
uv run python -m dev.kaldiroglu.command account-functions-standing-orders
```
