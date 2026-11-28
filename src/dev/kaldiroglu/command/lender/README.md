*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Command — the lender

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

An example in three steps. Somebody lends money and should not know who takes it, or what
is done with it.

![The lender](uml/Command%20-%20Lender%20-%20Class%20Diagram.png)

## The modules

| Module | What the lender knows | Pattern |
|---|---|---|
| `problem1.py` | The class `Borrower` and its method `borrow` | none |
| `problem2.py` | A protocol `Borrower` and its method `borrow` | Strategy: the object is hidden, the method is not |
| `pattern.py` | A protocol `Command` and its method `execute` | Command: the object and the action are both hidden |
| `functions.py` | A function from an amount to nothing | Command, with a plain function |

In `pattern.py`, `TaxOffice` takes the money for a tax debt. The lender calls the same
`execute(money)` and cannot tell that nothing was borrowed.

**What it leaves out.** The amount arrives when `execute` is called, not when the command
is made. So this command cannot be queued or undone without storing the amount somewhere
else. Compare `account.solution.Transaction`, whose `execute()` takes nothing.

## The version made of functions — `functions.py`

`pattern.Command` has one method, `execute(money)`, so it is a function from an amount to
nothing: `Callable[[int], None]`. In `functions.py`, `Lender.lend` takes one, and the run
lends to two plain functions, a borrower and a tax office. There is no `Command` protocol
and no command class. A bound method such as `received.append` works as well. The tax
office's function also prints the amount it receives:
`Receiving for the tax payment: 2000`. This is the form most Python code uses for a command
with no undo.

## Tests

`tests/command/test_lender.py` has four test classes, one per module: `TestProblem1`,
`TestProblem2`, `TestPattern` and `TestFunctions`, 15 tests in all. They read the type
hints of each lender's `lend` method (a class, a protocol, a `Command`, a `Callable`), check
that a class written in the test is accepted as a borrower or a command, that `TaxOffice`
does not use the amount, and what each run prints.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/command/test_lender.py

uv run python -m dev.kaldiroglu.command lender-problem1   # problem1.lend_once
uv run python -m dev.kaldiroglu.command lender-problem2   # problem2.lend_twice
uv run python -m dev.kaldiroglu.command lender-pattern    # pattern.lend_to_commands
uv run python -m dev.kaldiroglu.command lender-functions     # functions.lend_to_functions
```
