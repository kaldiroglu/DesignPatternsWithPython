"""The Facade of GoF's compiler: `Compiler` (GoF Motivation, p. 185; Sample Code, p. 191).

| GoF role          | Class                                                 |
|-------------------|-------------------------------------------------------|
| Facade            | `Compiler`                                            |
| subsystem classes | the classes of `parsing`, `program` and `generators`  |

Most clients want to turn source into code and do not care how. `compile` does the wiring
for them: a scanner, a builder, a parser, the parse tree, a code generator. The subsystem
stays open: a client that needs more may still use any of those classes directly, which is
GoF consequence 3, "It doesn't prevent applications from using subsystem classes if they
need to" (p. 188).
"""

from dev.kaldiroglu.facade.gof.generators import (
    BytecodeStream,
    CodeGenerator,
    StackMachineCodeGenerator,
)
from dev.kaldiroglu.facade.gof.parsing import Parser, Scanner
from dev.kaldiroglu.facade.gof.program import ProgramNodeBuilder


class Compiler:
    """The Facade: one method in front of the compiler subsystem."""

    def compile(self, source_code: str,
                generator: CodeGenerator | None = None) -> BytecodeStream:
        """Compiles `source_code` and returns the stream the code was written to.

        With no `generator` it writes stack machine code into a new stream, so a client
        needs to know nothing about code generators. A client that wants another machine
        passes its own generator, and gets back that generator's stream. GoF's own
        `Compiler::Compile` always uses the RISC generator; GoF add that the `Compiler`
        constructor could take a `CodeGenerator` parameter when there is more than one
        target machine (p. 191). Here `compile` takes it.
        """
        if generator is None:
            generator = StackMachineCodeGenerator(BytecodeStream())
        builder = ProgramNodeBuilder()
        Parser().parse(Scanner(source_code), builder)
        builder.root_node.traverse(generator)
        return generator.output
