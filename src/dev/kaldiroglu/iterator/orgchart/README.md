*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Iterator — reaching everyone in a department

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main Iterator example. A company is a tree: a department has members and
sub-departments. Payroll, the phone book and HR all need "everyone in this department",
and the department should not show how it stores people.

## The modules

| Module | What is in it |
|---|---|
| `domain.py` | `Employee`, a frozen dataclass that prints as `Ayse (CEO)`, and `listed()`, which prints a list as `[a, b, c]`. |
| `open_lists.py` | Stage one: `OpenDepartment`, which gives out its lists, and `payslips()`, one of its callers. |
| `copying.py` | Stage two: `CopyingDepartment`, which copies everyone into a new tuple. |
| `callback.py` | Stage three: `CallbackDepartment`, which walks itself and calls a function for each person, and the change report that has to copy both charts. |
| `solution.py` | The pattern: `Department`, whose walks are generators, and the change report that walks two charts with `zip`. |
| `iterator_classes.py` | `DepthFirstIterator` and `LevelOrderIterator`: the same two walks, written as classes. |

![The three designs without the pattern](uml/Iterator%20-%20Org%20Chart%20(Problem)%20-%20Class%20Diagram.png)

## The three designs without the pattern

| Stage | Class | What it gets right | What it costs |
|---|---|---|---|
| one | `open_lists.OpenDepartment` and `payslips()` | Simple | It gives out its internal lists. Every caller writes the same recursion and can change the lists. |
| two | `copying.CopyingDepartment` | One recursion; callers get a tuple they cannot change | It copies the whole department on every call, in one order only. |
| three | `callback.CallbackDepartment` | No copy; two orders | The department runs the walk. A caller cannot walk two departments side by side. |

**Where stage three fails.** After a reorganization HR asks: "What changed?" The report
must walk the old chart and the new chart together and stop at the first difference. With
callbacks it cannot, so `callback.first_difference` copies both departments into lists
first. GoF implementation issue 1 (who controls the iteration?) makes the same point:
comparing two collections is easy with an external iterator and "practically impossible"
with an internal one.

## The pattern — `solution.py`

![The pattern](uml/Iterator%20-%20Org%20Chart%20(Solution)%20-%20Class%20Diagram.png)

| Name | Role | What it does |
|---|---|---|
| `Department` | Aggregate | `__iter__` and `by_level()` are generators. It has no property for its lists. |
| the generator object | ConcreteIterator | Each call of `__iter__` or `by_level()` makes a new one, with its own position. |
| `first_difference`, `all_differences` | Client | Move two iterators forward together with `zip(before, after, strict=True)`. `first_difference` stops at the first difference; `all_differences` walks both charts to the end. |
| `sample_company()` | — | Builds the company that the runs use. Its three arguments name the head of sales, the exporter and the support person. |

The Iterator interface is the iterator protocol of the language: `__iter__` and
`__next__`, with `StopIteration` at the end. Because `Department` is iterable, a caller
writes `for employee in department`, and `list()`, `zip()`, `in` and `min()` work on it
too.

**Two charts side by side is `zip`.** `zip(company, reorganized)` asks each department for
an iterator and moves the two forward together. This is what the callback design could not
do. The report reads two people of each chart before it finds the new head of sales, and
reads no further. A test counts what it reads.

**Each walk fails fast, as a `dict` does.** The department counts the changes to its
members. If the members of the department a walk is reading change, the next step raises
`RuntimeError`. A person added to a department the walk has not reached yet is seen,
because nothing is copied.

## Generators, and the same walks as classes

A Python developer writes the walks as generators. A generator function reads as an
ordinary loop, and Python keeps its position between one `next()` and the next. That is
the ConcreteIterator: each generator object has its own position, so two walks of one
department do not disturb each other.

`iterator_classes.py` writes the same two walks as classes with `__iter__` and `__next__`.
They show what the generator keeps for you: a stack of departments still to visit (a queue
for the level order), the members of the current department, and the index of the next
one. They read the department's `_members` and `_units` directly. GoF implementation issue
6 (iterators may have privileged access) allows that, because an iterator is part of its
aggregate's design. GoF implementation issue 7 (iterators for composites) says that an
external iterator over a tree must remember where it is in the tree; the stack does that.
A test checks that the classes and the generators give the same orders.

## One run per slide

The runner is `python -m dev.kaldiroglu.iterator <run-name>`.

| Run name | Function | What it prints |
|---|---|---|
| `orgchart-problem-stage-one` | `open_lists.stage_one` | A caller removed Ali from the real list, and payroll pays Deniz only |
| `orgchart-problem-stage-two` | `copying.stage_two` | Every call makes a new copy: `True` |
| `orgchart-problem-stage-three` | `callback.stage_three` | The company level by level |
| `orgchart-problem-change-report` | `callback.change_report` | The first change, all three changes, and that both charts were copied first |
| `orgchart-two-orders` | `solution.two_orders` | The company department by department, then level by level |
| `orgchart-change-report` | `solution.change_report` | The first change and all three changes, with two iterators |
| `orgchart-iterator-classes` | `iterator_classes.walk_with_classes` | The two classes give the same orders as the two generators |

## Numbers in the runs

Every figure is asserted in `tests/iterator/test_orgchart_problem.py` and
`tests/iterator/test_orgchart_solution.py`:

| Claim | Test |
|---|---|
| The two orders differ only in rows 4 and 5 | `test_the_two_orders_differ_in_rows_four_and_five` |
| Three people are new, and the first difference is the head of sales | `test_the_first_difference_stops_at_the_first_of_three`, `test_all_differences_finds_all_three` |
| `zip` walks the two charts side by side | `test_two_charts_walked_side_by_side_with_zip` |
| The report reads two people of each chart, not six | `test_the_first_difference_reads_no_further` |
| The walks and the report copy nothing | `test_the_walks_copy_nothing` |
| A change during the walk raises `RuntimeError` | `test_adding_during_the_walk_fails` |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/iterator/test_orgchart_problem.py tests/iterator/test_orgchart_solution.py

# the three designs and the problem, one slide at a time
uv run python -m dev.kaldiroglu.iterator orgchart-problem-stage-one
uv run python -m dev.kaldiroglu.iterator orgchart-problem-stage-two
uv run python -m dev.kaldiroglu.iterator orgchart-problem-stage-three
uv run python -m dev.kaldiroglu.iterator orgchart-problem-change-report

# the pattern
uv run python -m dev.kaldiroglu.iterator orgchart-two-orders
uv run python -m dev.kaldiroglu.iterator orgchart-change-report
uv run python -m dev.kaldiroglu.iterator orgchart-iterator-classes
```
