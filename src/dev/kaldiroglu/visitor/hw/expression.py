"""Homework 3: an arithmetic expression as a tree, with three visitors.

The homework added `Neg`. That meant one new class and one new abstract method in
`ExprVisitor`, and then `Evaluator` and `Printer` could not be created until each had
`visit_neg`. A new operation, `DepthCounter`, was one new class and no other change. That
is GoF's trade-off: new operations are easy, new element classes are hard.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


class Expr(ABC):
    """The Element: an expression accepts a visitor and returns what the visitor returns."""

    @abstractmethod
    def accept[R](self, visitor: ExprVisitor[R]) -> R: ...


@dataclass(frozen=True)
class Num(Expr):
    value: int

    def accept[R](self, visitor: ExprVisitor[R]) -> R:
        return visitor.visit_num(self)


@dataclass(frozen=True)
class Add(Expr):
    left: Expr
    right: Expr

    def accept[R](self, visitor: ExprVisitor[R]) -> R:
        return visitor.visit_add(self)


@dataclass(frozen=True)
class Mul(Expr):
    left: Expr
    right: Expr

    def accept[R](self, visitor: ExprVisitor[R]) -> R:
        return visitor.visit_mul(self)


@dataclass(frozen=True)
class Neg(Expr):
    operand: Expr

    def accept[R](self, visitor: ExprVisitor[R]) -> R:
        return visitor.visit_neg(self)


class ExprVisitor[R](ABC):
    """The Visitor, generic in what it returns: one method for each kind of node."""

    @abstractmethod
    def visit_num(self, num: Num) -> R: ...

    @abstractmethod
    def visit_add(self, add: Add) -> R: ...

    @abstractmethod
    def visit_mul(self, mul: Mul) -> R: ...

    @abstractmethod
    def visit_neg(self, neg: Neg) -> R: ...


class Evaluator(ExprVisitor[int]):
    """Computes the value. The visitor walks the tree by calling `accept` on the children."""

    def visit_num(self, num: Num) -> int:
        return num.value

    def visit_add(self, add: Add) -> int:
        return add.left.accept(self) + add.right.accept(self)

    def visit_mul(self, mul: Mul) -> int:
        return mul.left.accept(self) * mul.right.accept(self)

    def visit_neg(self, neg: Neg) -> int:
        return -neg.operand.accept(self)


class Printer(ExprVisitor[str]):
    """Writes the expression with brackets around every sum and product."""

    def visit_num(self, num: Num) -> str:
        return str(num.value)

    def visit_add(self, add: Add) -> str:
        return f"({add.left.accept(self)} + {add.right.accept(self)})"

    def visit_mul(self, mul: Mul) -> str:
        return f"({mul.left.accept(self)} * {mul.right.accept(self)})"

    def visit_neg(self, neg: Neg) -> str:
        return f"-{neg.operand.accept(self)}"


class DepthCounter(ExprVisitor[int]):
    """A new operation: the depth of the tree. One new class; nothing else changed."""

    def visit_num(self, num: Num) -> int:
        return 1

    def visit_add(self, add: Add) -> int:
        return 1 + max(add.left.accept(self), add.right.accept(self))

    def visit_mul(self, mul: Mul) -> int:
        return 1 + max(mul.left.accept(self), mul.right.accept(self))

    def visit_neg(self, neg: Neg) -> int:
        return 1 + neg.operand.accept(self)


def expression() -> Expr:
    """`(2 + 3) * -4` as a tree."""
    return Mul(Add(Num(2), Num(3)), Neg(Num(4)))


def three_visitors() -> None:
    """Homework 3: one expression, printed, evaluated and measured by three visitors."""
    tree = expression()
    print(f"Expression: {tree.accept(Printer())}")
    print(f"Value:      {tree.accept(Evaluator())}")
    print(f"Depth:      {tree.accept(DepthCounter())}")
