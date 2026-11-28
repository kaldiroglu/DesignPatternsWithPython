*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-27*

# Strategy — the sorter

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A Strategy example from the earlier *Design Patterns 2.0* material. There are three sorting
algorithms, and the size of the list decides which one suits it: under a hundred elements
bubble sort, under a million quicksort, and at a million or more the library's own sort.

The choice is a real engineering decision. That is why the design without the pattern
deserves a fair look before it is taken apart.

![The sorter](uml/Strategy%20-%20Sorting%20-%20Class%20Diagram.png)

## The two modules

| Module | What it is |
|---|---|
| `problem.py` | `Sorter`, one class that both decides and implements. The `if`/`elif` on size sits above a bubble pass, a quicksort and a partition. |
| `solution.py` | The `Sorter` protocol and three sorters, `BubbleSorter`, `QuickSorter` and `LibrarySorter`, with `SortingContext` choosing. |

The class that uses the library's sort is `LibrarySorter`, and its name is `LibrarySort`.

## Why this example is here as well as the checkout

It makes a point the pricing example cannot make:

**The branch does not disappear.** `SortingContext` tests the same two thresholds that
`problem.Sorter` tests. What changed is that the class without the pattern implemented three
algorithms, and the context chooses between three objects and implements none. Strategy
separates deciding from doing. It does not remove the deciding.

A course that says the `if` goes away teaches something the code does not do. This example
is where that is said, and `test_the_branch_moved_rather_than_vanished` measures it: both
classes test the thresholds, and only one contains a partition.

The cost is the one GoF list: as algorithms are added, the method that chooses grows. A
registry keyed on the input, as `pricing.solution.CampaignBook` uses, is the usual next
step.

## The figures

Asserted in `tests/strategy/test_sorting.py`:

| Claim | Test |
|---|---|
| Both designs sort the same way | `test_the_designs_agree` |
| Both designs choose the same algorithm at every size | `test_the_same_thresholds` |
| The decision is testable without sorting a billion floats | `test_the_decision_is_separable` |
| The branch chooses; it does not implement | `test_the_branch_moved_rather_than_vanished` |
| A fourth algorithm is one class | `test_adding_an_algorithm` |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/strategy/test_sorting.py

uv run python -m dev.kaldiroglu.strategy sorting-problem   # problem.sort_three_sizes
uv run python -m dev.kaldiroglu.strategy sorting-pattern   # solution.sort_three_sizes
uv run python -m dev.kaldiroglu.strategy sorting           # both designs in one table
```
