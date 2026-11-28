"""Worked solutions for the three homework problems: the account printers, the folder tree
that walks itself, and the expression tree.
"""

import dataclasses
import inspect
import io

from printed import by, tidy_code_of

from dev.kaldiroglu.visitor.hw import account_print, expression, file_tree
from dev.kaldiroglu.visitor.hw.account_print import (
    Account,
    AccountVisitor,
    HtmlPrinter,
    TextPrinter,
)
from dev.kaldiroglu.visitor.hw.expression import DepthCounter, Evaluator, ExprVisitor, Printer
from dev.kaldiroglu.visitor.hw.file_tree import Folder, ListingVisitor, SizeVisitor

TEXT = [
    "Checking Ayse: 1200 (overdraft 500)",
    "Savings  Deniz: 5000 (3% interest)",
    "Loan     Mert: owes 20000, pays 900 a month",
]
HTML = [
    "<tr><td>Checking</td><td>Ayse</td><td>1200</td></tr>",
    "<tr><td>Savings</td><td>Deniz</td><td>5000</td></tr>",
    "<tr><td>Loan</td><td>Mert</td><td>-20000</td></tr>",
]
LISTING = ["project/", "  README.md (2)", "  src/", "    main.py (4)", "    order.py (6)",
           "  build.xml (3)"]


def _written_by(printer: type[TextPrinter] | type[HtmlPrinter]) -> list[str]:
    """The lines a printer writes to a string buffer it is given, for the three accounts."""
    out = io.StringIO()
    visitor: AccountVisitor = printer(out)
    for account in account_print.accounts():
        account.accept(visitor)
    return out.getvalue().splitlines()


# Homework 1: the account printers

def test_text_to_a_given_output() -> None:
    """the text printer writes one line per account to the output it is given"""
    assert _written_by(TextPrinter) == TEXT


def test_html_to_a_given_output() -> None:
    """the HTML printer writes one table row per account; a loan is a negative amount"""
    assert _written_by(HtmlPrinter) == HTML


def test_the_accounts_do_not_print() -> None:
    """the accounts do not print: Account has only an owner and accept"""
    assert [field.name for field in dataclasses.fields(Account)] == ["owner"]
    declared = [name for name, member in vars(Account).items()
                if inspect.isfunction(member) and not name.startswith("__")]
    assert declared == ["accept"]


def test_account_print_run() -> None:
    """the hw-accountprint run prints the three accounts as text, then as HTML"""
    assert by(account_print.text_then_html) == TEXT + HTML


# Homework 2: the folder tree

def test_the_listing() -> None:
    """the listing visitor indents by depth, using enter and leave"""
    listing = ListingVisitor()
    file_tree.project().accept(listing)

    assert listing.lines == LISTING


def test_the_total_size() -> None:
    """the size visitor adds up 2 + 4 + 6 + 3 = 15"""
    size = SizeVisitor()
    file_tree.project().accept(size)

    assert size.total == 15


def test_the_folder_walks() -> None:
    """Folder.accept does the walking: no visitor has a loop over the children"""
    assert "for child in self.children:" in tidy_code_of(Folder.accept)
    for visitor in (ListingVisitor, SizeVisitor):
        code = tidy_code_of(visitor)
        assert "for " not in code, visitor.__name__
        assert "children" not in code, visitor.__name__


def test_file_tree_run() -> None:
    """the hw-filetree run prints the listing, then the total size"""
    assert by(file_tree.listing_and_size) == [*LISTING, "Total size: 15"]


# Homework 3: the expression tree

def test_evaluate() -> None:
    """(2 + 3) * -4 evaluates to -20"""
    assert expression.expression().accept(Evaluator()) == -20


def test_depth() -> None:
    """the tree has a depth of 3"""
    assert expression.expression().accept(DepthCounter()) == 3


def test_print() -> None:
    """the printer writes the expression back with brackets"""
    assert expression.expression().accept(Printer()) == "((2 + 3) * -4)"


def test_four_visit_methods() -> None:
    """the visitor has one abstract visit method for each of the four node classes"""
    assert len(ExprVisitor.__abstractmethods__) == 4


def test_expression_run() -> None:
    """the hw-expression run prints the expression, its value and its depth"""
    assert by(expression.three_visitors) == [
        "Expression: ((2 + 3) * -4)",
        "Value:      -20",
        "Depth:      3",
    ]
