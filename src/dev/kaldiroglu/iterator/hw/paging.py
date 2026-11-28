"""Homework 3: walk every item of a paged result without loading every page.

The caller sees one long sequence and writes a simple loop. Behind it, the iterator asks
the source for the next page only when the current one is used up. A caller that stops
after the first match never causes the later pages to be fetched; `pages_fetched` shows how
many were.
"""

from collections.abc import Callable, Iterator, Sequence

type PageSource[T] = Callable[[int], Sequence[T]]
"""Where the pages come from: a web service, a database, a file. One call returns one page,
by its number from 0. An empty page means there is nothing more."""


class PagedIterator[T]:
    """An iterator over the items of every page, which fetches a page only when it needs one.

    It is a class, not a generator, because the caller reads `pages_fetched` from it.
    """

    def __init__(self, source: PageSource[T]) -> None:
        self._source = source
        self._page_number = 0
        self._pages_fetched = 0
        self._current: Iterator[T] = iter(())
        self._finished = False

    def __iter__(self) -> PagedIterator[T]:
        return self

    def __next__(self) -> T:
        while True:
            try:
                return next(self._current)
            except StopIteration:
                if self._finished:
                    raise
            page = self._source(self._page_number)
            self._page_number += 1
            self._pages_fetched += 1
            self._finished = not page
            self._current = iter(page)

    @property
    def pages_fetched(self) -> int:
        return self._pages_fetched


def stop_early() -> None:
    """Searches paged results and stops early, so the pages after the stop are never fetched."""

    def five_pages(number: int) -> list[str]:
        print(f"  fetching page {number}")
        return [f"p{number}a", f"p{number}b"] if number < 5 else []

    results = PagedIterator(five_pages)
    print("Looking for p1a in five pages of results:")
    for item in results:
        print(f"  read {item}")
        if item == "p1a":
            break
    print(f"Found p1a. Pages fetched: {results.pages_fetched} of 5.")
