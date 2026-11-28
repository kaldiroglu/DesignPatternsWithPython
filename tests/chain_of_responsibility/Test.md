*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Tests — Chain of Responsibility

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

82 pytest tests in eight test modules, in one flat folder. They check every figure and
every printed line of the Chain of Responsibility examples: the four expense designs
without the pattern and the two own expenses that stage three approves, the chain with an
audit log, the same chain kept as a list, GoF's help before and after the pattern and
through the parent link, the call center, the homework, what each run prints, and that the
runner starts every run.

All 82 are **unit tests**: no network and no files written. Fifteen start the runner in a
separate Python process, as a trainer does in class. The folder runs in under a second.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_expense_problem.py` | 18 | Stage one keeps the rule, names each approver twice in one function, and repeats the own-expense rule in four branches. Stage two keeps the rule, copies it into each of four classes, and each approver creates the next one by class. Stage three has no names and no submitter rule, approves Burak's and Cem's own expenses (exactly two), and its order comes from the limits. The skipping table keeps the rule, sends Burak's 5,000 to Cem and Cem's 30,000 to Deniz, and holds the rule in one loop. What the four problem runs print. |
| `test_expense_solution.py` | 9 | The six answers of the chain. The audit log saw all 6. The end of the chain answers. An approver checks both its limit and the submitter. Burak's 800 goes to Elif. A finance check is one more handler and sees three expenses. No handler names an approver, and an approver creates no handler. What the two solution runs print. |
| `test_list_chain.py` | 6 | The list gives the same answers as the linked chain. No handler holds another handler. One loop does the passing. The order of the list is the order of the chain. The audit log saw all six. What the run prints. |
| `test_help.py` | 8 | The print button answers itself; the OK button gets its dialog's help; the font button gets the editor's; a chain with no help still answers. Before the pattern one `match` knows four control names. The application is not a widget, and `_successor` is the one link. What the two runs print. |
| `test_parent_link.py` | 4 | The parent link gives the same help as the successor link. `parent` is the only field that holds a widget. `path` and `handle_help` both follow it. What the run prints. |
| `test_call_center.py` | 9 | Standard, gold and VIP customers reach the right desk. A higher desk serves lower customers. With the VIP desk first, it answers all three. A customer no desk serves is told so. The VIP desk has no next desk. What the two runs print. |
| `test_homework.py` | 11 | The maintenance queue: each request finds its developer, and a request nobody takes goes back to the team lead. The middleware chain: every link runs, the admin check stops a request, and the list decides the order. The cash machine: 370 is paid, 380 and 260 leave 10, and 260 can be paid by another split. What the three homework runs print. |
| `test_runner.py` | 17 | With no name, the runner lists all 15 runs. Each of the 15 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **82** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results.

Several read source code. `printed.tidy_code_of` takes a class or a function and returns
its code without comments and docstrings. Those that count names, calls and loops:

- `test_stage_one_names_everyone` and `test_stage_one_repeats_the_rule_in_every_branch`
  count the names, the four `return "approved by ` lines and the four `submitter !=` tests
  in `one_method.approve`.
- `test_stage_two_copies_the_rule_into_every_class` and `test_stage_two_fixes_the_order`
  count the rule in each approver class, and `Manager()`, `Director()` and `Cfo()` in the
  class before.
- `test_skipping_table_holds_the_rule_in_a_loop` finds one `for`, one `submitter` and one
  call to `_approvers_from` in `SkippingLimitTable`.
- `test_the_help_function_knows_every_control` counts the four control names in the cases
  of `help_for`.
- `test_the_loop_does_the_passing` and `test_two_methods_use_the_parent` find the loop in
  `ApprovalChain` and the two uses of `parent` in `parent.Widget`.

Four of them prove that some code contains no X:

- `test_stage_two_fixes_the_order`: `Cfo` names no other approver class.
- `test_stage_three_has_no_names`: `LimitTable` has no approver name and no `submitter`.
- `test_skipping_table_holds_the_rule_in_a_loop`: `SkippingLimitTable` has no approver name.
- `test_no_link_names_another`: `ExpenseHandler` and `Approver` have no approver name, and
  `Approver._try_to_handle` names no handler class.

On 2026-11-29 each of the four was tried against a changed copy of the code, and each
failed as it should, alone in its module; the file was then put back and compared with
`cmp`: `if TeamLead else ""` on the last return of `Cfo.approve`; an
`if expense.submitter == "Burak": pass` in `LimitTable.approve`; an
`or approver == "Elif" == ""` in the test of `SkippingLimitTable.approve`; an
`if self.name == "Elif": pass` in `Approver._try_to_handle`, and in a second try an
`AuditLog().handle(expense)` there.

The others inspect objects: `vars()` of a handler, to find the attributes that hold
another handler or widget, `issubclass`, and `vars()` of a class.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list.
- **No random choices.** Every run sends fixed requests, so every run prints the same lines
  each time.

## Run it with

```bash
cd "Design Patterns with Python"

# all 82
uv run pytest tests/chain_of_responsibility

# one module
uv run pytest tests/chain_of_responsibility/test_expense_problem.py

# one test
uv run pytest -k test_stage_three_breaks_the_rule
```
