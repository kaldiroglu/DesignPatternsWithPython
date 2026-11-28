"""The errors the course quotes: a missing case is an error, not a wrong total.

Python finds some of them when the program runs: a class with an abstract method that it
does not write cannot be created, and `TypeError` says which method is missing. The others
are found by a type checker, before the program runs. Those tests write a small module to a
temporary folder. The module imports the real checkout code and makes one mistake, and the
test runs mypy on it and checks the error mypy reports, word for word.
"""

import re
import runpy
import textwrap
from pathlib import Path

import pytest
from mypy import api
from printed import SRC

from dev.kaldiroglu.visitor.checkout import methods, solution

_ERROR = re.compile(r"^[^:]+:\d+: error: (.*)$")


@pytest.fixture(scope="module")
def cache(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """One mypy cache for the module, in a temporary folder, so the checks after the first
    reuse what mypy learned about the standard library.
    """
    return tmp_path_factory.mktemp("mypy-cache")


@pytest.fixture(autouse=True)
def source_path(monkeypatch: pytest.MonkeyPatch) -> None:
    """mypy finds the course's code through MYPYPATH, set to src/ for each test."""
    monkeypatch.setenv("MYPYPATH", str(SRC))


def _errors_of(source: str, folder: Path, cache: Path) -> list[str]:
    """Runs mypy on `source` and returns each error message
    without the file name, the line number and the error code.
    """
    module = folder / "snippet.py"
    module.write_text(textwrap.dedent(source), encoding="utf-8")
    report, errors, _ = api.run([
        str(module),
        "--cache-dir", str(cache),
        "--no-site-packages",
        "--explicit-package-bases",
        "--hide-error-codes",
        "--no-error-summary",
        "--no-color-output",
    ])
    assert not errors, errors
    found = [_ERROR.match(line) for line in report.splitlines()]
    return [match.group(1) for match in found if match]


def test_stage_two_without_a_fallback_for_item(tmp_path: Path, cache: Path) -> None:
    """stage two without a function for Item: a `singledispatch` function whose first
    argument may only be a book, food or electronics. The loop over a list of items calls
    it with an `Item`, and mypy refuses the call.

    The same fact as a tax class with one method for each kind and none for an item: no
    function takes an `Item`.
    """
    errors = _errors_of("""
        from functools import singledispatch

        from dev.kaldiroglu.visitor.checkout.common import Book, Electronics, Food, Item

        @singledispatch
        def tax_of(item: Book | Food | Electronics) -> int:
            return 0

        def total(cart: list[Item]) -> int:
            total = 0
            for item in cart:
                total += tax_of(item)
            return total
        """, tmp_path, cache)

    assert len(errors) == 1, errors
    assert errors[0].startswith('Argument 1 to "tax_of" has incompatible type "Item"'), errors


def test_without_accept_no_visit_takes_an_item(tmp_path: Path, cache: Path) -> None:
    """without accept, the loop must call a visit method itself, and no visit method takes
    an `Item`: mypy refuses `visitor.visit_book(item)` for an item of any kind
    """
    errors = _errors_of("""
        from dev.kaldiroglu.visitor.checkout.solution import Item, ItemVisitor

        def total(cart: list[Item], visitor: ItemVisitor[int]) -> int:
            total = 0
            for item in cart:
                total += visitor.visit_book(item)
            return total
        """, tmp_path, cache)

    assert len(errors) == 1, errors
    assert errors[0].startswith(
        'Argument 1 to "visit_book" of "ItemVisitor" has incompatible type "Item"'), errors


def test_a_visitor_without_visit_gift_card() -> None:
    """a visitor written before gift cards, without visit_gift_card, cannot be created"""
    class OldTax(solution.ItemVisitor[int]):
        def visit_book(self, book: solution.Book) -> int:
            return 0

        def visit_food(self, food: solution.Food) -> int:
            return 0

        def visit_electronics(self, electronics: solution.Electronics) -> int:
            return 0

    with pytest.raises(TypeError) as error:
        OldTax()  # type: ignore[abstract]

    assert str(error.value) == ("Can't instantiate abstract class OldTax without an"
                                " implementation for abstract method 'visit_gift_card'")


def test_a_new_element_needs_its_visit(tmp_path: Path, cache: Path) -> None:
    """a new element's accept calls `visitor.visit_voucher(self)`, and mypy reports it until
    ItemVisitor has a method for it
    """
    errors = _errors_of("""
        from dev.kaldiroglu.visitor.checkout.solution import Item, ItemVisitor

        class Voucher(Item):
            def accept[R](self, visitor: ItemVisitor[R]) -> R:
                return visitor.visit_voucher(self)
        """, tmp_path, cache)

    assert len(errors) == 1, errors
    assert errors[0].startswith('"ItemVisitor[R]" has no attribute "visit_voucher"'), errors


def test_a_default_visit_hides_the_missing_case(tmp_path: Path, cache: Path) -> None:
    """a visit_gift_card with a body in the visitor's base class, and not abstract, lets an
    older visitor be created again: Python raises nothing, and mypy reports nothing
    """
    source = """
        from abc import ABC, abstractmethod

        from dev.kaldiroglu.visitor.checkout.solution import Book, Electronics, Food, GiftCard

        class VisitorWithDefault[R](ABC):
            @abstractmethod
            def visit_book(self, book: Book) -> R: ...

            @abstractmethod
            def visit_food(self, food: Food) -> R: ...

            @abstractmethod
            def visit_electronics(self, electronics: Electronics) -> R: ...

            def visit_gift_card(self, gift_card: GiftCard) -> R | None:
                return None

        class OldTax(VisitorWithDefault[int]):
            def visit_book(self, book: Book) -> int:
                return 0

            def visit_food(self, food: Food) -> int:
                return 0

            def visit_electronics(self, electronics: Electronics) -> int:
                return 0

        OLD_TAX = OldTax()
        """

    assert _errors_of(source, tmp_path, cache) == []
    created = runpy.run_path(str(tmp_path / "snippet.py"))
    assert type(created["OLD_TAX"]).__name__ == "OldTax"


def test_a_match_without_gift_card(tmp_path: Path, cache: Path) -> None:
    """a match over the union of items without a GiftCard case: the item that reaches
    assert_never is a gift card, and mypy reports it
    """
    errors = _errors_of("""
        from typing import assert_never

        from dev.kaldiroglu.visitor.checkout.matching import Book, Electronics, Food, Item

        def tax_of(item: Item) -> int:
            match item:
                case Book():
                    return 2
                case Food():
                    return 1
                case Electronics():
                    return 100
                case _:
                    assert_never(item)
        """, tmp_path, cache)

    assert errors == ['Argument 1 to "assert_never" has incompatible type "GiftCard";'
                      ' expected "Never"']


def test_stage_one_needs_every_operation() -> None:
    """stage one: a new item class without tax cannot be created"""
    class GiftCard(methods.Item):
        @property
        def shipping_cost(self) -> int:
            return 0

        @property
        def receipt_line(self) -> str:
            return self.name

    with pytest.raises(TypeError) as error:
        GiftCard("Gift card", 100)  # type: ignore[abstract]

    assert "without an implementation for abstract method 'tax'" in str(error.value)
