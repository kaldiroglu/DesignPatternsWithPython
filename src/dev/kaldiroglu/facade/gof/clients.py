"""Two clients of GoF's compiler. In GoF's Collaborations (p. 187), clients send their
requests to the facade, and clients that use the facade do not have to reach the subsystem.

`compile_source` uses the facade and nothing else: it names no scanner, parser or code
generator. `compile_for_risc` needs more than the facade's default, so it also names two
subsystem classes, a code generator and the stream it writes to, and still lets the facade
do the rest.
"""

from dev.kaldiroglu.facade.gof.compiler import Compiler
from dev.kaldiroglu.facade.gof.generators import BytecodeStream, RiscCodeGenerator

SOURCE = """\
x = 3
y = 4
z = x + y - 1
return z
"""
"""The program both clients compile: assignment, addition, subtraction and return."""


def compile_source() -> None:
    """A client of the facade: one call turns the source into stack machine code."""
    print("== Source ==")
    print(SOURCE)

    compiler = Compiler()

    print("== Bytecode (stack machine — the facade's default) ==")
    print(compiler.compile(SOURCE))


def compile_for_risc() -> None:
    """A client that chooses the code generator, and still calls the facade."""
    compiler = Compiler()

    print("== Same source, RISC target (subsystem still reachable directly) ==")
    risc = BytecodeStream()
    compiler.compile(SOURCE, RiscCodeGenerator(risc))
    print(risc)
