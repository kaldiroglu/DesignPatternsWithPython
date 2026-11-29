"""GoF's compiler: one call for most clients, and the whole subsystem still open to the
clients that need more.
"""

import ast
import inspect

import pytest
from printed import SRC, by, tidy_code_of

from dev.kaldiroglu.facade.gof import clients, compiler, generators, parsing, program
from dev.kaldiroglu.facade.gof.clients import SOURCE
from dev.kaldiroglu.facade.gof.compiler import Compiler
from dev.kaldiroglu.facade.gof.generators import (
    BytecodeStream,
    CodeGenerator,
    RiscCodeGenerator,
    StackMachineCodeGenerator,
)
from dev.kaldiroglu.facade.gof.parsing import Kind, Parser, Scanner, Token
from dev.kaldiroglu.facade.gof.program import ProgramNode, ProgramNodeBuilder

SUBSYSTEM = (parsing, program, generators)

STACK_CODE = [
    "PUSH 3", "STORE x",
    "PUSH 4", "STORE y",
    "LOAD x", "LOAD y", "ADD", "PUSH 1", "SUB", "STORE z",
    "LOAD z", "RETURN",
]

RISC_CODE = [
    "LOADI R0, 3", "STORE x, R0",
    "LOADI R1, 4", "STORE y, R1",
    "LOAD R2, x", "LOAD R3, y", "ADD R4, R2, R3", "LOADI R5, 1", "SUB R6, R4, R5",
    "STORE z, R6",
    "LOAD R7, z", "RET R7",
]


def by_hand(source: str, generator: CodeGenerator) -> BytecodeStream:
    """The wiring the facade saves a client: scanner, builder, parser, tree, generator."""
    builder = ProgramNodeBuilder()
    Parser().parse(Scanner(source), builder)
    builder.root_node.traverse(generator)
    return generator.output


def subsystem_class_names() -> set[str]:
    """The public classes the three subsystem modules define."""
    return {name for module in SUBSYSTEM for name, value in vars(module).items()
            if inspect.isclass(value) and value.__module__ == module.__name__
            and not name.startswith("_")}


def test_the_public_subsystem_classes() -> None:
    """the subsystem's public classes, read from its modules: a class added or removed
    changes the list. `Kind` is the kind of a `Token`, kept beside it."""
    public = sorted(
        name
        for module in SUBSYSTEM
        for name, value in vars(module).items()
        if inspect.isclass(value)
        and value.__module__ == module.__name__
        and not name.startswith("_")
    )

    assert public == [
        "BytecodeStream", "CodeGenerator", "Kind", "Parser", "ProgramNode",
        "ProgramNodeBuilder", "RiscCodeGenerator", "Scanner", "StackMachineCodeGenerator",
        "Token",
    ]


def test_one_call_replaces_the_whole_subsystem() -> None:
    """one call gives the code that the subsystem gives when a client wires it by hand"""
    output = Compiler().compile(SOURCE)

    assert isinstance(output, BytecodeStream)
    assert list(output.instructions) == list(
        by_hand(SOURCE, StackMachineCodeGenerator(BytecodeStream())).instructions)
    assert list(output.instructions) == STACK_CODE


def test_the_facade_is_small() -> None:
    """the facade's own surface is one method, `compile(source_code, generator)`, and the
    generator may be left out"""
    public = [name for name, _ in inspect.getmembers(Compiler, inspect.isfunction)
              if not name.startswith("_")]
    parameters = inspect.signature(Compiler.compile).parameters

    assert public == ["compile"]
    assert list(parameters) == ["self", "source_code", "generator"]
    assert parameters["generator"].default is None


def test_the_subsystem_stays_reachable() -> None:
    """a client that needs more can still wire the subsystem itself (GoF consequence 3:
    "It doesn't prevent applications from using subsystem classes if they need to.")"""
    output = by_hand(SOURCE, RiscCodeGenerator(BytecodeStream()))

    assert list(output.instructions) == RISC_CODE


def test_the_facade_offers_the_same_choice() -> None:
    """and the facade itself takes a code generator, so one call can target either machine"""
    stack = BytecodeStream()
    risc = BytecodeStream()

    assert Compiler().compile(SOURCE, StackMachineCodeGenerator(stack)) is stack
    assert Compiler().compile(SOURCE, RiscCodeGenerator(risc)) is risc

    assert list(stack.instructions) == STACK_CODE
    assert list(risc.instructions) == RISC_CODE


def imported_modules(module_name: str) -> set[str]:
    """Every module a source file imports, read from its syntax tree, not its text."""
    path = SRC / (module_name.replace(".", "/") + ".py")
    modules = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
        elif isinstance(node, ast.Import):
            modules |= {alias.name for alias in node.names}
    return modules


def test_the_subsystem_knows_nothing_about_the_facade() -> None:
    """no subsystem module imports the facade's module (GoF Participants: subsystem classes
    "have no knowledge of the facade")"""
    for module in SUBSYSTEM:
        assert compiler.__name__ not in imported_modules(module.__name__), module.__name__


def test_the_plain_client_names_no_subsystem_class() -> None:
    """the client of the facade names `Compiler` and no class of the subsystem"""
    code = tidy_code_of(clients.compile_source)

    assert "Compiler()" in code
    assert not {name for name in subsystem_class_names() if name in code}


def test_the_node_classes_are_private_to_the_subsystem() -> None:
    """the builder hands out nodes typed as `ProgramNode`; the node classes have underscore
    names, the private part of the subsystem (GoF implementation issue 2, public versus
    private subsystem classes)"""
    builder = ProgramNodeBuilder()
    node = builder.new_binary_operator("+", builder.new_constant(1), builder.new_variable("x"))

    assert isinstance(node, ProgramNode)
    assert type(node).__name__.startswith("_")
    assert not [name for name in vars(program) if "Node" in name and not name.startswith("_")
                and name not in ("ProgramNode", "ProgramNodeBuilder")]


def test_the_scanner_and_the_tokens() -> None:
    """the scanner gives tokens one at a time and keeps giving EOF at the end"""
    scanner = Scanner("z = x + 12\n")

    assert [str(scanner.scan()) for _ in range(7)] == [
        "IDENT('z')", "ASSIGN('=')", "IDENT('x')", "PLUS('+')", "INT('12')", "NEWLINE", "EOF"]
    assert scanner.peek() == Token(Kind.EOF, "")
    assert scanner.scan() == Token(Kind.EOF, "")


def test_bad_source_is_refused() -> None:
    """a character the language does not have, and a statement that is not complete, raise
    `ValueError`"""
    with pytest.raises(ValueError, match=r"Unexpected character: '\*'"):
        Compiler().compile("x = 3 * 4")
    with pytest.raises(ValueError, match=r"Expected a number or variable but found EOF"):
        Compiler().compile("x = 3 +")
    with pytest.raises(ValueError, match=r"Expected ASSIGN but found INT\('3'\)"):
        Compiler().compile("x 3")


def test_the_compile_run() -> None:
    """the source, then the stack machine code the facade gives by default"""
    assert by(clients.compile_source) == [
        "== Source ==", "x = 3", "y = 4", "z = x + y - 1", "return z", "",
        "== Bytecode (stack machine — the facade's default) ==",
        *STACK_CODE,
    ]


def test_the_risc_run() -> None:
    """the same source, compiled for the RISC machine through the facade"""
    assert by(clients.compile_for_risc) == [
        "== Same source, RISC target (subsystem still reachable directly) ==",
        *RISC_CODE,
    ]
