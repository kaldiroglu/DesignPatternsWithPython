"""Interpreter: a small rule language for a shop, such as "category is books and price
below 50" (Design Patterns, pp. 243-255).

Each grammar rule is one class, and a sentence is a tree of these objects: a Composite.
Every class has `interpret`, which evaluates its part of the sentence against a product,
the context. `str()` of a rule gives the sentence back.

The rules can also be joined with Python's operators: `a & b` is `And(a, b)`, `a | b` is
`Or(a, b)` and `~a` is `Not(a)`. The operators build the same tree, so the rule prints and
interprets the same.

The tree is built by the client. Turning the text of a rule into a tree is parsing, and
the pattern does not cover it: GoF Interpreter implementation issue 1 (creating the
abstract syntax tree). The operations are inside the rule classes, which suits a small
language with few operations. When the operations grow, GoF suggest moving them into
visitors: GoF Interpreter implementation issue 2 (defining the Interpret operation).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    """The Context the rules are interpreted against: one product in a shop."""

    name: str
    category: str
    price: int


class Rule(ABC):
    """The AbstractExpression: a rule holds for a product or it does not."""

    @abstractmethod
    def interpret(self, product: Product) -> bool:
        """Whether the rule holds for the product."""

    @abstractmethod
    def __str__(self) -> str:
        """The rule as it is written."""

    def __and__(self, other: Rule) -> And:
        return And(self, other)

    def __or__(self, other: Rule) -> Or:
        return Or(self, other)

    def __invert__(self) -> Not:
        return Not(self)


@dataclass(frozen=True)
class CategoryIs(Rule):
    """A TerminalExpression: the product is in this category."""

    category: str

    def interpret(self, product: Product) -> bool:
        return product.category == self.category

    def __str__(self) -> str:
        return f"category is {self.category}"


@dataclass(frozen=True)
class PriceBelow(Rule):
    """A TerminalExpression: the product costs less than this."""

    limit: int

    def interpret(self, product: Product) -> bool:
        return product.price < self.limit

    def __str__(self) -> str:
        return f"price below {self.limit}"


@dataclass(frozen=True)
class And(Rule):
    """A NonterminalExpression: both rules hold."""

    left: Rule
    right: Rule

    def interpret(self, product: Product) -> bool:
        return self.left.interpret(product) and self.right.interpret(product)

    def __str__(self) -> str:
        return f"({self.left} and {self.right})"


@dataclass(frozen=True)
class Or(Rule):
    """A NonterminalExpression: at least one rule holds."""

    left: Rule
    right: Rule

    def interpret(self, product: Product) -> bool:
        return self.left.interpret(product) or self.right.interpret(product)

    def __str__(self) -> str:
        return f"({self.left} or {self.right})"


@dataclass(frozen=True)
class Not(Rule):
    """A NonterminalExpression: the rule does not hold."""

    rule: Rule

    def interpret(self, product: Product) -> bool:
        return not self.rule.interpret(product)

    def __str__(self) -> str:
        return f"not {self.rule}"


def discount() -> Rule:
    """The shop's discount rule, built by hand:
    (category is books and price below 50) or (category is food and not price below 20).
    """
    return Or(
        And(CategoryIs("books"), PriceBelow(50)),
        And(CategoryIs("food"), Not(PriceBelow(20))),
    )


def four_products() -> None:
    """Interpreter: one discount rule, interpreted against four products."""
    rule = discount()
    print(f"Rule: {rule}")
    products = [Product("Novel", "books", 40), Product("Atlas", "books", 80),
                Product("Coffee", "food", 30), Product("Tea", "food", 10)]
    for product in products:
        result = "discount" if rule.interpret(product) else "no discount"
        print(f"  {product.name}, {product.category}, {product.price}: {result}")
