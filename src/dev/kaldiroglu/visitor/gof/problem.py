"""GoF's motivation, before the pattern: a syntax tree whose node classes do every job the
compiler runs on them.

Type checking, code generation and pretty-printing are three unrelated jobs, and each one
is spread over four classes. A fourth job, such as a count of the nodes, is an edit to
`Node` and to every node class.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


class Node(ABC):
    """A node of the syntax tree, with the three jobs as abstract methods."""

    @abstractmethod
    def type_check(self, assigned: set[str], errors: list[str]) -> None:
        """Adds an error for each variable used before it is assigned."""

    @abstractmethod
    def generate_code(self, code: list[str]) -> None:
        """Adds the code for a stack machine: children first, then the node."""

    @abstractmethod
    def pretty_print(self) -> str:
        """The node as text."""


@dataclass(frozen=True)
class AssignmentNode(Node):
    """`variable = value`"""

    variable: str
    value: Node

    def type_check(self, assigned: set[str], errors: list[str]) -> None:
        self.value.type_check(assigned, errors)
        assigned.add(self.variable)

    def generate_code(self, code: list[str]) -> None:
        self.value.generate_code(code)
        code.append(f"STORE {self.variable}")

    def pretty_print(self) -> str:
        return f"{self.variable} = {self.value.pretty_print()}"


@dataclass(frozen=True)
class VariableRefNode(Node):
    """A use of a variable."""

    name: str

    def type_check(self, assigned: set[str], errors: list[str]) -> None:
        if self.name not in assigned:
            errors.append(f"{self.name} is used before it is assigned")

    def generate_code(self, code: list[str]) -> None:
        code.append(f"LOAD {self.name}")

    def pretty_print(self) -> str:
        return self.name


@dataclass(frozen=True)
class ConstantNode(Node):
    """A number written in the program."""

    value: int

    def type_check(self, assigned: set[str], errors: list[str]) -> None:
        pass

    def generate_code(self, code: list[str]) -> None:
        code.append(f"PUSH {self.value}")

    def pretty_print(self) -> str:
        return str(self.value)


@dataclass(frozen=True)
class AddNode(Node):
    """`left + right`"""

    left: Node
    right: Node

    def type_check(self, assigned: set[str], errors: list[str]) -> None:
        self.left.type_check(assigned, errors)
        self.right.type_check(assigned, errors)

    def generate_code(self, code: list[str]) -> None:
        self.left.generate_code(code)
        self.right.generate_code(code)
        code.append("ADD")

    def pretty_print(self) -> str:
        return f"{self.left.pretty_print()} + {self.right.pretty_print()}"


def program() -> list[Node]:
    """The program `y = 2`, `x = y + 1`, `z = w + x`, as three statements."""
    return [
        AssignmentNode("y", ConstantNode(2)),
        AssignmentNode("x", AddNode(VariableRefNode("y"), ConstantNode(1))),
        AssignmentNode("z", AddNode(VariableRefNode("w"), VariableRefNode("x"))),
    ]


def listed(items: list[str]) -> str:
    """A list as the runs print it: `[a, b, c]`."""
    return f"[{', '.join(items)}]"


def every_job_in_every_node() -> None:
    """Before the pattern: the nodes print, check and generate code themselves."""
    assigned: set[str] = set()
    errors: list[str] = []
    code: list[str] = []
    for statement in program():
        print(statement.pretty_print())
        statement.type_check(assigned, errors)
        statement.generate_code(code)
    print(f"Errors: {listed(errors)}")
    print(f"Code:   {listed(code)}")
    print("Each of the three jobs is written in all four node classes.")
