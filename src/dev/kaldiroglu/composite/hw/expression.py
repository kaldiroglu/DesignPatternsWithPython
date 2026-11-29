"""Homework 2: `(3 + 4) * (10 - 2) / 4`, built as objects and worked out by recursion.

| GoF role  | Class                                          |
|-----------|------------------------------------------------|
| Component | `Expression`, a protocol                       |
| Leaf      | `Number`                                       |
| Composite | `BinaryOperation`, and `Add`, `Subtract`, `Multiply`, `Divide` |

Here the tree is the data. In the org chart the hierarchy stands for something in the
world; here the hierarchy is the arithmetic, and the recursion in `evaluate` is the
working out. `BinaryOperation` holds exactly two children, not a list: a Composite must hold
components, not any number of them.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar, Protocol, runtime_checkable


@runtime_checkable
class Expression(Protocol):
    """The Component: anything that can be worked out."""

    def evaluate(self) -> float: ...

    def to_text(self) -> str:
        """With every bracket, so that the shape of the tree shows in the text."""
        ...

    @property
    def node_count(self) -> int:
        """How many numbers and operations this expression is made of."""
        ...


@dataclass(frozen=True)
class Number:
    """A Leaf: a number. It is its own value, and has nothing below it."""

    value: float

    def evaluate(self) -> float:
        return self.value

    def to_text(self) -> str:
        return str(int(self.value)) if float(self.value).is_integer() else str(self.value)

    @property
    def node_count(self) -> int:
        return 1


@dataclass(frozen=True)
class BinaryOperation(ABC):
    """The Composite: an operation on two sub-expressions. Holding two is as much a
    composite as a directory holding a hundred."""

    left: Expression
    right: Expression
    symbol: ClassVar[str]

    @abstractmethod
    def evaluate(self) -> float: ...

    def to_text(self) -> str:
        return f"({self.left.to_text()} {self.symbol} {self.right.to_text()})"

    @property
    def node_count(self) -> int:
        return 1 + self.left.node_count + self.right.node_count


class Add(BinaryOperation):
    symbol = "+"

    def evaluate(self) -> float:
        return self.left.evaluate() + self.right.evaluate()


class Subtract(BinaryOperation):
    symbol = "-"

    def evaluate(self) -> float:
        return self.left.evaluate() - self.right.evaluate()


class Multiply(BinaryOperation):
    symbol = "*"

    def evaluate(self) -> float:
        return self.left.evaluate() * self.right.evaluate()


class Divide(BinaryOperation):
    """An operation that can fail. It raises `ZeroDivisionError` instead of giving a number,
    because a wrong number is worse than no number."""

    symbol = "/"

    def evaluate(self) -> float:
        divisor = self.right.evaluate()
        if divisor == 0:
            raise ZeroDivisionError(f"division by zero in {self.to_text()}")
        return self.left.evaluate() / divisor


def sample() -> Expression:
    """`(3 + 4) * (10 - 2) / 4`"""
    return Divide(Multiply(Add(Number(3), Number(4)), Subtract(Number(10), Number(2))),
                  Number(4))


def evaluate_the_tree() -> None:
    """The tree worked out, a sub-expression swapped for a number, and a division by zero."""
    expression = sample()
    print(f"expression : {expression.to_text()}")
    print(f"value      : {expression.evaluate()}")
    print(f"nodes      : {expression.node_count}")

    print()
    print("A leaf and an operation are the same type to the client, so a")
    print("sub-expression can be swapped for a number and nothing above it")
    print("notices:")
    simplified = Divide(Number(56), Number(4))
    print(f"  {simplified.to_text()} = {simplified.evaluate()}")
    print(f"  same answer, {simplified.node_count} nodes instead of {expression.node_count}")

    print()
    print("And a node that cannot answer says so, loudly:")
    try:
        Divide(Number(1), Subtract(Number(5), Number(5))).evaluate()
    except ZeroDivisionError as error:
        print(f"  {error}")
