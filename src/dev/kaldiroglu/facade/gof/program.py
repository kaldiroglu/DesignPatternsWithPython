"""Subsystem classes of GoF's compiler: the parse tree and the builder that makes it (GoF
Sample Code, pp. 189–190).

`ProgramNode` is the type every node has. The node classes start with an underscore: only
`ProgramNodeBuilder` creates them, and only a code generator visits them, so no client of
the subsystem needs their names. This is GoF implementation issue 2 (public versus private
subsystem classes), p. 188: the builder and the node type are the public part of the
subsystem, the node classes the private part. Python does not stop a caller from using
them; the underscore tells the reader not to.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal, Protocol, runtime_checkable

if TYPE_CHECKING:
    from dev.kaldiroglu.facade.gof.generators import CodeGenerator

type Operator = Literal["+", "-"]


@runtime_checkable
class ProgramNode(Protocol):
    """Subsystem class: a node of the parse tree. `traverse` asks the code generator to
    write the code for this node and for the nodes under it."""

    def traverse(self, generator: CodeGenerator) -> None: ...


@dataclass
class _BlockNode:
    """The root: the statements of the program, in order."""

    statements: list[ProgramNode] = field(default_factory=list)

    def add(self, statement: ProgramNode) -> None:
        self.statements.append(statement)

    def traverse(self, generator: CodeGenerator) -> None:
        for statement in self.statements:
            statement.traverse(generator)


@dataclass(frozen=True)
class _ConstantNode:
    """An expression: a whole number."""

    value: int

    def traverse(self, generator: CodeGenerator) -> None:
        generator.emit_push_constant(self.value)


@dataclass(frozen=True)
class _VariableRefNode:
    """An expression: the value of a variable."""

    name: str

    def traverse(self, generator: CodeGenerator) -> None:
        generator.emit_load(self.name)


@dataclass(frozen=True)
class _BinaryOpNode:
    """An expression: `left + right` or `left - right`."""

    operator: Operator
    left: ProgramNode
    right: ProgramNode

    def traverse(self, generator: CodeGenerator) -> None:
        self.left.traverse(generator)
        self.right.traverse(generator)
        match self.operator:
            case "+":
                generator.emit_add()
            case "-":
                generator.emit_subtract()


@dataclass(frozen=True)
class _AssignmentNode:
    """A statement: give a variable the value of an expression."""

    variable: str
    expression: ProgramNode

    def traverse(self, generator: CodeGenerator) -> None:
        self.expression.traverse(generator)
        generator.emit_store(self.variable)


@dataclass(frozen=True)
class _ReturnNode:
    """A statement: return the value of an expression."""

    expression: ProgramNode

    def traverse(self, generator: CodeGenerator) -> None:
        self.expression.traverse(generator)
        generator.emit_return()


class ProgramNodeBuilder:
    """Subsystem class: makes the nodes of the parse tree for the parser, and keeps the
    statements of the program in its root node. The parser calls its `new_...` methods and
    never names a node class."""

    def __init__(self) -> None:
        self._root = _BlockNode()

    def new_constant(self, value: int) -> ProgramNode:
        return _ConstantNode(value)

    def new_variable(self, name: str) -> ProgramNode:
        return _VariableRefNode(name)

    def new_binary_operator(self, operator: str, left: ProgramNode,
                            right: ProgramNode) -> ProgramNode:
        match operator:
            case "+" | "-":
                return _BinaryOpNode(operator, left, right)
            case _:
                raise ValueError(f"Unknown operator: '{operator}'")

    def new_assignment(self, variable: str, expression: ProgramNode) -> ProgramNode:
        return _AssignmentNode(variable, expression)

    def new_return(self, expression: ProgramNode) -> ProgramNode:
        return _ReturnNode(expression)

    def add_statement(self, statement: ProgramNode) -> None:
        """Adds one statement at the end of the program."""
        self._root.add(statement)

    @property
    def root_node(self) -> ProgramNode:
        """The whole program, as GoF's `GetRootNode` gives it."""
        return self._root
