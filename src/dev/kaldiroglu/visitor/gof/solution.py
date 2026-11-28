"""GoF's compiler with the pattern: the nodes only accept a visitor, and each job is one
visitor class.

`NodeVisitor` has one method for each node class, named after the class:
`visit_assignment`, `visit_variable_ref`, `visit_constant` and `visit_add`. GoF name them
the same way (`VisitAssignment`, `VisitVariableReference`).

The visitors walk the tree themselves: a visitor calls `accept` on a node's children. This
is one answer to GoF implementation issue 2 (who is responsible for traversing the object
structure?). A visitor also keeps state between nodes: the type checker remembers the
variables assigned so far.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from dev.kaldiroglu.visitor.gof.problem import listed


class Node(ABC):
    """The Element: a node only accepts a visitor. It knows no compiler job."""

    @abstractmethod
    def accept(self, visitor: NodeVisitor) -> None:
        """Calls the visitor's method for this node's class."""


@dataclass(frozen=True)
class AssignmentNode(Node):
    """A ConcreteElement: `variable = value`"""

    variable: str
    value: Node

    def accept(self, visitor: NodeVisitor) -> None:
        visitor.visit_assignment(self)


@dataclass(frozen=True)
class VariableRefNode(Node):
    """A ConcreteElement: a use of a variable."""

    name: str

    def accept(self, visitor: NodeVisitor) -> None:
        visitor.visit_variable_ref(self)


@dataclass(frozen=True)
class ConstantNode(Node):
    """A ConcreteElement: a number written in the program."""

    value: int

    def accept(self, visitor: NodeVisitor) -> None:
        visitor.visit_constant(self)


@dataclass(frozen=True)
class AddNode(Node):
    """A ConcreteElement: `left + right`"""

    left: Node
    right: Node

    def accept(self, visitor: NodeVisitor) -> None:
        visitor.visit_add(self)


class NodeVisitor(ABC):
    """The Visitor: one operation for each node class."""

    @abstractmethod
    def visit_assignment(self, node: AssignmentNode) -> None: ...

    @abstractmethod
    def visit_variable_ref(self, node: VariableRefNode) -> None: ...

    @abstractmethod
    def visit_constant(self, node: ConstantNode) -> None: ...

    @abstractmethod
    def visit_add(self, node: AddNode) -> None: ...


class TypeCheckingVisitor(NodeVisitor):
    """A ConcreteVisitor: reports each variable used before it is assigned.

    It keeps the variables assigned so far, so one checker can run over several statements.
    """

    def __init__(self) -> None:
        self._assigned: set[str] = set()
        self._errors: list[str] = []

    @property
    def errors(self) -> list[str]:
        """A copy of the errors, in the order they were found."""
        return list(self._errors)

    def visit_assignment(self, node: AssignmentNode) -> None:
        node.value.accept(self)
        self._assigned.add(node.variable)

    def visit_variable_ref(self, node: VariableRefNode) -> None:
        if node.name not in self._assigned:
            self._errors.append(f"{node.name} is used before it is assigned")

    def visit_constant(self, node: ConstantNode) -> None:
        pass

    def visit_add(self, node: AddNode) -> None:
        node.left.accept(self)
        node.right.accept(self)


class CodeGeneratingVisitor(NodeVisitor):
    """A ConcreteVisitor: code for a stack machine. Children first, then the node."""

    def __init__(self) -> None:
        self._code: list[str] = []

    @property
    def code(self) -> list[str]:
        """A copy of the code, one instruction per item."""
        return list(self._code)

    def visit_assignment(self, node: AssignmentNode) -> None:
        node.value.accept(self)
        self._code.append(f"STORE {node.variable}")

    def visit_variable_ref(self, node: VariableRefNode) -> None:
        self._code.append(f"LOAD {node.name}")

    def visit_constant(self, node: ConstantNode) -> None:
        self._code.append(f"PUSH {node.value}")

    def visit_add(self, node: AddNode) -> None:
        node.left.accept(self)
        node.right.accept(self)
        self._code.append("ADD")


class PrettyPrintingVisitor(NodeVisitor):
    """A ConcreteVisitor: prints the program back as text."""

    def __init__(self) -> None:
        self._parts: list[str] = []

    @property
    def text(self) -> str:
        """The text written so far."""
        return "".join(self._parts)

    def visit_assignment(self, node: AssignmentNode) -> None:
        self._parts.append(f"{node.variable} = ")
        node.value.accept(self)

    def visit_variable_ref(self, node: VariableRefNode) -> None:
        self._parts.append(node.name)

    def visit_constant(self, node: ConstantNode) -> None:
        self._parts.append(str(node.value))

    def visit_add(self, node: AddNode) -> None:
        node.left.accept(self)
        self._parts.append(" + ")
        node.right.accept(self)


def program() -> list[Node]:
    """The program `y = 2`, `x = y + 1`, `z = w + x`, as three statements."""
    return [
        AssignmentNode("y", ConstantNode(2)),
        AssignmentNode("x", AddNode(VariableRefNode("y"), ConstantNode(1))),
        AssignmentNode("z", AddNode(VariableRefNode("w"), VariableRefNode("x"))),
    ]


def three_visitors() -> None:
    """With the pattern: the same program, error and code, from three visitors."""
    checker = TypeCheckingVisitor()
    generator = CodeGeneratingVisitor()
    for statement in program():
        printer = PrettyPrintingVisitor()
        statement.accept(printer)
        print(printer.text)
        statement.accept(checker)
        statement.accept(generator)
    print(f"Errors: {listed(checker.errors)}")
    print(f"Code:   {listed(generator.code)}")
