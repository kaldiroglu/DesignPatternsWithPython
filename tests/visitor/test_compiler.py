"""GoF's compiler (Design Patterns, pp. 331-344), before and after the pattern, on the
program y = 2, x = y + 1, z = w + x.
"""

import inspect

from printed import by

from dev.kaldiroglu.visitor.gof import problem
from dev.kaldiroglu.visitor.gof.solution import (
    CodeGeneratingVisitor,
    ConstantNode,
    Node,
    NodeVisitor,
    PrettyPrintingVisitor,
    TypeCheckingVisitor,
    program,
    three_visitors,
)

CODE = ["PUSH 2", "STORE y", "LOAD y", "PUSH 1", "ADD", "STORE x", "LOAD w", "LOAD x", "ADD",
        "STORE z"]
JOBS = {"type_check", "generate_code", "pretty_print"}
NODES_BEFORE = [problem.AssignmentNode, problem.VariableRefNode, problem.ConstantNode,
                problem.AddNode]

BODY = [
    "y = 2",
    "x = y + 1",
    "z = w + x",
    "Errors: [w is used before it is assigned]",
    "Code:   [PUSH 2, STORE y, LOAD y, PUSH 1, ADD, STORE x, LOAD w, LOAD x, ADD, STORE z]",
]
"""What both designs print for y = 2, x = y + 1, z = w + x."""


def _methods_of(owner: type) -> set[str]:
    """The names of the functions written in the class itself, without the dunder methods."""
    return {name for name, member in vars(owner).items()
            if inspect.isfunction(member) and not name.startswith("__")}


def test_type_checking() -> None:
    """the type checker reports that w is used before it is assigned"""
    checker = TypeCheckingVisitor()
    for statement in program():
        statement.accept(checker)

    assert checker.errors == ["w is used before it is assigned"]


def test_the_checker_keeps_its_state() -> None:
    """the type checker keeps its state: one checker run over the program twice reports the
    error twice
    """
    checker = TypeCheckingVisitor()
    for statement in program() + program():
        statement.accept(checker)

    assert checker.errors == ["w is used before it is assigned"] * 2


def test_code_generation() -> None:
    """the code generator handles the children first, and the code ends LOAD w, LOAD x, ADD,
    STORE z
    """
    generator = CodeGeneratingVisitor()
    for statement in program():
        statement.accept(generator)

    assert generator.code == CODE
    assert generator.code[6:] == ["LOAD w", "LOAD x", "ADD", "STORE z"]


def test_pretty_printing() -> None:
    """the pretty printer prints the program back"""
    lines = []
    for statement in program():
        printer = PrettyPrintingVisitor()
        statement.accept(printer)
        lines.append(printer.text)

    assert lines == ["y = 2", "x = y + 1", "z = w + x"]


def test_before_the_pattern_the_same_results() -> None:
    """before the pattern, the nodes give the same errors, code and text"""
    assigned: set[str] = set()
    errors: list[str] = []
    code: list[str] = []
    lines = []
    for statement in problem.program():
        lines.append(statement.pretty_print())
        statement.type_check(assigned, errors)
        statement.generate_code(code)

    assert lines == ["y = 2", "x = y + 1", "z = w + x"]
    assert errors == ["w is used before it is assigned"]
    assert code == CODE


def test_four_nodes_three_jobs() -> None:
    """before the pattern, four node classes each carry all three jobs"""
    assert _methods_of(problem.Node) == JOBS
    for node in NODES_BEFORE:
        assert _methods_of(node) == JOBS, node.__name__


def test_a_new_job_changes_five_classes() -> None:
    """before the pattern, a new job changes Node and all four node classes"""
    # Each job is an abstract method of Node, with no body to inherit ...
    assert problem.Node.__abstractmethods__ == frozenset(JOBS)
    # ... and every node class is a direct subclass that writes each job itself, so a new
    # job is a new method in Node and in each of the four classes.
    assert problem.Node.__subclasses__() == NODES_BEFORE
    for node in NODES_BEFORE:
        assert node.__bases__ == (problem.Node,), node.__name__
    places = [problem.Node, *problem.Node.__subclasses__()]
    assert len(places) == 5


def test_nodes_only_accept() -> None:
    """with the pattern, a node only accepts, and the visitor has one method per node class"""
    assert _methods_of(Node) == {"accept"}
    assert sorted(_methods_of(NodeVisitor)) == ["visit_add", "visit_assignment",
                                                "visit_constant", "visit_variable_ref"]


def test_one_accept_two_jobs() -> None:
    """one node held as a Node: accept calls visit_constant, and each visitor does its own
    job
    """
    node: Node = ConstantNode(2)
    generator = CodeGeneratingVisitor()
    printer = PrettyPrintingVisitor()
    node.accept(generator)
    node.accept(printer)

    assert generator.code == ["PUSH 2"]
    assert printer.text == "2"


def test_problem_run() -> None:
    """the gof-problem run prints the program, the error and the code, then the cost"""
    assert by(problem.every_job_in_every_node) == [
        *BODY, "Each of the three jobs is written in all four node classes."]


def test_solution_run() -> None:
    """the gof-solution run prints the same program, error and code with visitors"""
    assert by(three_visitors) == BODY
