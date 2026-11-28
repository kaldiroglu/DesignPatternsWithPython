"""The shop's rule language, taught as the Interpreter section of the Visitor course."""

import dataclasses

from printed import by

from dev.kaldiroglu.visitor.interpreter.rules import (
    And,
    CategoryIs,
    Not,
    Or,
    PriceBelow,
    Product,
    Rule,
    discount,
    four_products,
)


def test_four_products() -> None:
    """the Novel and the Coffee get a discount, and the Atlas and the Tea do not"""
    rule = discount()

    assert rule.interpret(Product("Novel", "books", 40))
    assert not rule.interpret(Product("Atlas", "books", 80))
    assert rule.interpret(Product("Coffee", "food", 30))
    assert not rule.interpret(Product("Tea", "food", 10))


def test_the_limits() -> None:
    """the limits are strict below 50 and inclusive at 20"""
    rule = discount()

    assert not rule.interpret(Product("Book", "books", 50)), "50 is not below 50"
    assert rule.interpret(Product("Rice", "food", 20)), "food at 20 or more"
    assert not rule.interpret(Product("Lamp", "home", 5)), "another category"


def test_the_rule_as_text() -> None:
    """the rule prints itself as it is written, and the operators build the same tree"""
    assert str(discount()) == ("((category is books and price below 50) or "
                               "(category is food and not price below 20))")
    with_operators = ((CategoryIs("books") & PriceBelow(50))
                      | (CategoryIs("food") & ~PriceBelow(20)))
    assert with_operators == discount()


def test_five_rule_classes() -> None:
    """Rule has exactly five subclasses, each a frozen dataclass"""
    subclasses = Rule.__subclasses__()

    assert subclasses == [CategoryIs, PriceBelow, And, Or, Not]
    for subclass in subclasses:
        assert dataclasses.is_dataclass(subclass), subclass.__name__
        assert subclass.__dataclass_params__.frozen, subclass.__name__  # type: ignore[attr-defined]


def test_interpreter_run() -> None:
    """the interpreter run prints the rule and the result for four products"""
    assert by(four_products) == [
        "Rule: ((category is books and price below 50) or (category is food and not price"
        " below 20))",
        "  Novel, books, 40: discount",
        "  Atlas, books, 80: no discount",
        "  Coffee, food, 30: discount",
        "  Tea, food, 10: no discount",
    ]
