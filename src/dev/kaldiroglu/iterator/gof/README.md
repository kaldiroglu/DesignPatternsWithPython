*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Iterator — GoF's own example

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 257-271. A list should let clients walk its elements without showing
how it stores them, and more than one walk may be needed at the same time.

![GoF's lists](uml/Iterator%20-%20List%20(GoF)%20-%20Class%20Diagram.png)

## The modules

| Module | What is in it |
|---|---|
| `common.py` | `Employee`, the three names, and `listed()`, which prints a list as `[a, b, c]`. |
| `problem.py` | `CursorList`, the list that keeps its own cursor, and the run that pairs three employees. |
| `solution.py` | The `Iterator` protocol, the two lists, the three iterators, `print_employees()`, and two runs. |
| `traverser.py` | `ListTraverser` and `PrintNEmployees`: GoF's internal iterator, and its run. |

## Before the pattern — `problem.CursorList`

The list walks itself: `first`, `next`, `is_done` and `current_item` are on the list, and
so is the cursor they move. A loop inside a loop moves the same cursor. Pairing three
employees with each other gives 3 pairs instead of 9.

## After it — `solution` and `traverser`

| Class | GoF participant | What it does |
|---|---|---|
| `Iterator` | Iterator | A protocol with GoF's four operations: `first`, `next`, `is_done`, `current_item` |
| `AbstractList` | Aggregate | An abstract base class. `create_iterator()` is a factory method. |
| `List` | ConcreteAggregate | Stored in a Python list. `len()` and `[index]` work on it. |
| `ChainList` | ConcreteAggregate | Stored as linked nodes (GoF use a skip list) |
| `ListIterator`, `ReverseListIterator` | ConcreteIterator | Front to back, and back to front, over `List` |
| `ChainListIterator` | ConcreteIterator | Follows the links of `ChainList` |
| `print_employees()` | Client | Works with any `Iterator` of employees |
| `ListTraverser`, `PrintNEmployees` | Internal iterator | The traverser runs the loop; `process_item` returns `False` to stop |

`current_item()` past the end raises `IndexError("the walk is over")`.

This example keeps GoF's four operations on purpose, because they name each part of a
walk. The iterator protocol of the language does the same job with one method:
`__next__` returns the current item and moves on, and it raises `StopIteration` where GoF
ask `is_done()`. Starting again, GoF's `first()`, means asking for a new iterator. The org
chart example shows that form, which is the one a Python developer writes.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `gof-problem` | `problem.pair_everyone` | 3 pairs instead of 9: the inner loop moved the only cursor |
| `gof-two-iterators` | `solution.two_iterators` | All 9 pairs, with two iterators |
| `gof-polymorphic-iteration` | `solution.polymorphic_iteration` | One client walks a list backwards and walks a chain list |
| `gof-internal-iterator` | `traverser.internal_iterator` | `PrintNEmployees` stops after two employees |

`solution.sample_list()` and `solution.sample_chain()` build the three employees that the
last three runs use.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/iterator/test_lists.py

uv run python -m dev.kaldiroglu.iterator gof-problem
uv run python -m dev.kaldiroglu.iterator gof-two-iterators
uv run python -m dev.kaldiroglu.iterator gof-polymorphic-iteration
uv run python -m dev.kaldiroglu.iterator gof-internal-iterator
```
