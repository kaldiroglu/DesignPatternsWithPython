"""Stage one: one class that chooses a sorting algorithm and contains all three."""

import random


class Sorter:
    """Stage one: three sorting algorithms in one class, chosen by a branch on the list's size.

    A small list can be bubble sorted; a large one is best given to the library. So the
    choice is a real engineering decision. That is why this design deserves a fair look
    before it is taken apart.

    The cost is that the class does two different jobs at once: it decides which algorithm
    suits the input, and it implements all three. Neither job can be changed, read or tested
    without the other.
    """

    def __init__(self) -> None:
        self.last_used = "none"
        """How the last call was sorted, so a test can see the decision."""

    def sort(self, values: list[float]) -> None:
        size = len(values)

        if size < 100:
            self.last_used = "BubbleSort"
            for counter in range(size - 1):
                for index in range(size - 1 - counter):
                    if values[index] > values[index + 1]:
                        values[index], values[index + 1] = values[index + 1], values[index]
        elif size < 1_000_000:
            self.last_used = "QuickSort"
            self._quicksort(values, 0, size - 1)
        else:
            self.last_used = "LibrarySort"
            values.sort()

    def _quicksort(self, a: list[float], left: int, right: int) -> None:
        if right <= left:
            return
        i = self._partition(a, left, right)
        self._quicksort(a, left, i - 1)
        self._quicksort(a, i + 1, right)

    @staticmethod
    def _partition(a: list[float], left: int, right: int) -> int:
        # The middle as pivot, so sorted input does not make the recursion deep.
        middle = (left + right) // 2
        a[middle], a[right] = a[right], a[middle]
        i, j = left, right
        while True:
            while a[i] < a[right]:
                i += 1
            j -= 1
            while a[right] < a[j] and j > left:
                j -= 1
            if i >= j:
                break
            a[i], a[j] = a[j], a[i]
        a[i], a[right] = a[right], a[i]
        return i


def sort_three_sizes() -> None:
    """Sorts lists of three sizes with one class that chooses the algorithm and contains all three."""
    sorter = Sorter()

    small = [5.0, 3.0, 9.0, 1.0, 7.0]
    sorter.sort(small)
    print(f"Sorted {small} with {sorter.last_used}")

    for size in [5_000, 1_000_000]:
        generator = random.Random(42)
        values = [generator.uniform(0, 1000) for _ in range(size)]
        sorter.sort(values)
        print(f"Sorted {size} numbers with {sorter.last_used}")
    print("One class holds the choice and all three algorithms.")
