*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Chain of Responsibility — who approves an expense

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main Chain of Responsibility example. A company has a rule for expenses: every expense
is approved by someone with enough authority, and never by the person who spent it. That is
the promise of the story. Elif leads the team (up to 1,000), Burak manages (10,000), Cem
directs (50,000), and Deniz is the CFO (200,000). Emre is an engineer.

## The modules

| Module | What is in it |
|---|---|
| `common.py` | `Expense`, a frozen dataclass, and `six_expenses()`, the six expenses every stage runs on. |
| `one_method.py` | Stage one: one function, `approve`, with one `if` per level. |
| `approver_chain.py` | Stage two: `TeamLead`, `Manager`, `Director` and `Cfo`; each creates the next one by class. |
| `limit_table.py` | Stage three: `LimitTable`, a table from each approver to their limit. |
| `skipping_table.py` | Stage three repaired in the table: `SkippingLimitTable` skips the submitter in a loop. |
| `solution.py` | The pattern: `ExpenseHandler`, `Approver`, `AuditLog`, and the chain of the runs. |
| `list_chain.py` | The same chain, kept as a list: `Link`, `Approver`, `AuditLog`, `ApprovalChain`. |

![The designs without the pattern](uml/Chain%20of%20Responsibility%20-%20Expense%20(Problem)%20-%20Class%20Diagram.png)

## The designs without the pattern

| Stage | Where | What it gets right | What it costs |
|---|---|---|---|
| one | `one_method.approve` | Correct for all six expenses. | Every name, limit and rule is in one function. |
| two | `approver_chain.TeamLead` and the others | Each rule is with its approver. | Each approver creates the next one by class, so the order is fixed in the code. |
| three | `limit_table.LimitTable` | No names in the code. A new level is one more row. | It chooses by amount alone. |

**Where stage three fails.** Burak spends 5,000 on a conference. The table sends it to
Burak, who approves his own expense. Cem's 30,000 goes to Cem in the same way. Stages one
and two send them to Cem and Deniz.

**Repairing stage three in the table.** `SkippingLimitTable` moves on to the next higher
limit when the approver it finds is the submitter. Its answers are right. But one method
still decides for every approver: the approvers are only names, so a rule for one of them
puts that name back in the method. The loop walks the rows in order of limit, as a chain
walks its links, but no approver decides anything.

The table is built from a `dict` of names and limits, `FOUR_LIMITS`. It keeps the rows
sorted by limit, and `bisect` finds the first limit that covers the amount. So the limits
decide the order, not the order of the rows in the `dict`.

## The pattern — `solution.py`

![The pattern](uml/Chain%20of%20Responsibility%20-%20Expense%20(Solution)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `ExpenseHandler` | Handler | Holds the link to the next handler; asks itself first, then passes the expense on |
| `Approver` | ConcreteHandler | Approves if the amount is within its limit and the expense is not its own |
| `AuditLog` | ConcreteHandler | Records every expense and always passes it on |
| `sample_chain()` | Client | Builds the chain: the audit log, then the four approvers |

**The link is in the base class.** `ExpenseHandler` is an abstract base class, and the
design taught here is inheritance: every handler gets the link and the passing from it.
`then(handler)` links the next handler and returns it, so a chain is written in one line.
`handle` is marked `@final`, and each handler writes only `_try_to_handle`, which returns
the answer or `None` to pass the expense on.

**The end of the chain is a real case.** The link is `ExpenseHandler | None`, and a new
handler starts with `None`. When the last handler does not answer, `handle` returns "no one
may approve it" instead of failing. This is GoF consequence 3 (receipt isn't guaranteed):
the 500,000 for a new office passes every approver.

**The link is named `_next`.** The deck calls it the `next` field. A leading underscore
keeps it private, and the name does not hide the built-in `next`.

**A handler may act and still pass the request on.** `AuditLog` records every expense, even
the one nobody may approve, and the approvers do not change. A finance check between Burak
and Cem would be one more handler in the same way.

![Burak's conference along the chain](uml/Chain%20of%20Responsibility%20-%20Expense%20(Solution)%20-%20Sequence%20Diagram.png)

The sequence diagram follows Burak's 5,000 for a conference: the audit log records it,
Elif's limit is too low, Burak is the submitter, and Cem approves it.

## A variation — `list_chain.py`

![The chain kept as a list](uml/Chain%20of%20Responsibility%20-%20Expense%20(List)%20-%20Class%20Diagram.png)

The same chain, kept as a list instead of a link in each handler. `ApprovalChain` holds the
handlers in order, and one `for` loop in its `handle` asks each one in turn and returns the
first answer. `Link` is a protocol with one method, `try_to_handle`, and no handler holds
another handler. So `Approver` here can be a frozen dataclass.

| Name | GoF role | What it does |
|---|---|---|
| `Link` | Handler | Answers by its own rule, or returns `None` to let the next one try |
| `Approver`, `AuditLog` | ConcreteHandler | The same rules as in `solution.py` |
| `ApprovalChain` | — | Keeps the handlers in a list, and passes the expense along it |

Each handler still decides by its own rule. That is the difference from
`SkippingLimitTable`, whose loop walks names and makes every decision itself.

The module is named `list_chain`, not `list`, so that its name does not read as the
built-in `list`.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `expense-problem-stage-one` | `one_method.stage_one` | Stage one's answer for each of the six expenses |
| `expense-problem-stage-two` | `approver_chain.stage_two` | Stage two's answer for each of the six expenses |
| `expense-problem-stage-three` | `limit_table.stage_three` | Stage three's answers, with the two own expenses marked |
| `expense-problem-skipping-table` | `skipping_table.skipping_table` | The skipping table's answer for each expense |
| `expense-six-expenses` | `solution.six_expenses_everywhere` | The three stages and the chain, side by side |
| `expense-audit-log` | `solution.audit_log` | The chain's answers, then "The audit log saw 6 expenses." |
| `expense-list-chain` | `list_chain.list_chain` | The six answers of the chain kept as a list |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/chain_of_responsibility/test_expense_problem.py \
    tests/chain_of_responsibility/test_expense_solution.py \
    tests/chain_of_responsibility/test_list_chain.py

# the designs without the pattern, one stage at a time
uv run python -m dev.kaldiroglu.chain_of_responsibility expense-problem-stage-one
uv run python -m dev.kaldiroglu.chain_of_responsibility expense-problem-stage-two
uv run python -m dev.kaldiroglu.chain_of_responsibility expense-problem-stage-three
uv run python -m dev.kaldiroglu.chain_of_responsibility expense-problem-skipping-table

# the pattern
uv run python -m dev.kaldiroglu.chain_of_responsibility expense-six-expenses
uv run python -m dev.kaldiroglu.chain_of_responsibility expense-audit-log

# the variation: the chain kept as a list
uv run python -m dev.kaldiroglu.chain_of_responsibility expense-list-chain
```
