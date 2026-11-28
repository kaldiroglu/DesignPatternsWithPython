"""Three sorting algorithms, and the size of the list decides which one is used.

This example makes a point the pricing example does not: the branch does not disappear when
the pattern is applied. It stops implementing and starts choosing.
"""

import random

from printed import by, code_of, tidy_code_of

from dev.kaldiroglu.strategy.sorting import problem, solution
from dev.kaldiroglu.strategy.sorting.problem import Sorter as NaiveSorter
from dev.kaldiroglu.strategy.sorting.solution import QuickSorter, Sorter, SortingContext


def shuffled(size: int) -> list[float]:
    generator = random.Random(42)  # fixed seed: the same list every run
    return [generator.random() * 1000 for _ in range(size)]


def code_lines(code: str) -> int:
    return sum(1 for line in code.splitlines() if line.strip())


def test_quicksort_on_sorted_input() -> None:
    """quicksort handles sorted input of 50,000 elements: the middle pivot keeps the recursion shallow"""
    expected = [float(i) for i in range(50_000)]

    already_sorted = list(expected)
    QuickSorter().sort(already_sorted)
    assert already_sorted == expected

    reversed_values = expected[::-1]
    QuickSorter().sort(reversed_values)
    assert reversed_values == expected


def test_the_designs_agree() -> None:
    """both designs sort the same list into the same order"""
    expected = sorted(shuffled(50))

    by_branch = shuffled(50)
    NaiveSorter().sort(by_branch)

    by_strategy = shuffled(50)
    SortingContext().sort(by_strategy)

    assert by_branch == expected
    assert by_strategy == expected


def test_the_same_thresholds() -> None:
    """the size decides, and both designs decide the same way"""
    naive = NaiveSorter()
    context = SortingContext()

    for size in [10, 99, 100, 5_000]:
        a = shuffled(size)
        b = list(a)
        naive.sort(a)
        context.sort(b)
        assert naive.last_used == context.last_used, f"size {size}"

    assert context.sorter_for(99).name == "BubbleSort"
    assert context.sorter_for(100).name == "QuickSort"
    assert context.sorter_for(1_000_000).name == "LibrarySort"


def test_the_decision_is_separable() -> None:
    """the decision can be tested without sorting anything"""
    context = SortingContext()

    # This is why deciding is kept apart from doing: the test asks which algorithm the
    # context would choose for a billion elements, without creating a billion floats.
    assert context.sorter_for(1_000_000_000).name == "LibrarySort"
    assert context.sorter_for(50) is context.sorter_for(60)
    assert context.sorter_for(50) is not context.sorter_for(5_000)


def test_the_branch_moved_rather_than_vanished() -> None:
    """the branch survives the pattern, but it selects instead of implementing"""
    naive = tidy_code_of(NaiveSorter)
    context = tidy_code_of(SortingContext)

    # Both test the same two thresholds.
    assert "100" in naive and "1_000_000" in naive
    assert "BUBBLE_LIMIT" in context and "QUICK_LIMIT" in context

    # The naive class carries the algorithms too: a bubble pass, a quicksort and a
    # partition. The context carries none of them.
    assert "self._quicksort(" in naive and "self._partition(" in naive
    assert "return self._bubble_sorter" in context and "_partition(" not in context, \
        "the context selects; it must not implement"

    # Measured, not described: the naive class has more lines of code than the class that
    # only decides.
    naive_lines = code_lines(code_of(NaiveSorter))
    context_lines = code_lines(code_of(SortingContext))
    assert naive_lines > context_lines, f"{naive_lines} lines against {context_lines}"


def test_adding_an_algorithm() -> None:
    """a fourth algorithm is one class, and the context is the only edit"""

    class InsertionSort:
        name = "InsertionSort"

        def sort(self, values: list[float]) -> None:
            for i in range(1, len(values)):
                key = values[i]
                j = i - 1
                while j >= 0 and values[j] > key:
                    values[j + 1] = values[j]
                    j -= 1
                values[j + 1] = key

    insertion = InsertionSort()
    values = shuffled(30)
    expected = sorted(values)
    insertion.sort(values)

    assert values == expected
    assert isinstance(insertion, Sorter), "a name and a sort method make it a Sorter"
    # Nothing in solution was edited to write this, which the naive design could not
    # manage. But to choose it, SortingContext must still change. GoF list that cost, and
    # it is the reason a registry usually follows.


def test_the_problem_run_prints_three_sizes() -> None:
    """the problem run sorts three sizes with the one class that holds all three algorithms"""
    assert by(problem.sort_three_sizes) == [
        "Sorted [1.0, 3.0, 5.0, 7.0, 9.0] with BubbleSort",
        "Sorted 5000 numbers with QuickSort",
        "Sorted 1000000 numbers with LibrarySort",
        "One class holds the choice and all three algorithms.",
    ]


def test_the_pattern_run_prints_three_sizes() -> None:
    """the pattern run sorts three sizes through the context, and names the choice for a billion"""
    assert by(solution.sort_three_sizes) == [
        "Sorted [1.0, 3.0, 5.0, 7.0, 9.0] with BubbleSort",
        "Sorted 5000 numbers with QuickSort",
        "Sorted 1000000 numbers with LibrarySort",
        "For a billion numbers the context would choose LibrarySort,"
        " and nothing was sorted to find out.",
    ]
