"""Subsystem classes of GoF's compiler: the code generators and the stream they write to
(GoF Sample Code, pp. 189–190).

GoF name two code generators, `StackMachineCodeGenerator` and `RISCCodeGenerator`, "that
generate machine code for different hardware architectures" (p. 190). Both are here. A
node of the parse tree calls the `emit_...` methods while it is traversed, and each
generator writes the instructions of its own machine.
"""

from abc import ABC, abstractmethod


class BytecodeStream:
    """Subsystem class: the output of the compiler. In the book it is a stream of bytecode
    objects; here it is a list of readable instructions."""

    def __init__(self) -> None:
        self._instructions: list[str] = []

    def put(self, instruction: str) -> None:
        self._instructions.append(instruction)

    @property
    def instructions(self) -> tuple[str, ...]:
        return tuple(self._instructions)

    def __str__(self) -> str:
        return "\n".join(self._instructions)


class CodeGenerator(ABC):
    """Subsystem class: the base class of the code generators. Each subclass writes the
    instructions of one machine into `output`."""

    def __init__(self, output: BytecodeStream) -> None:
        self.output = output

    @abstractmethod
    def emit_push_constant(self, value: int) -> None: ...

    @abstractmethod
    def emit_load(self, variable: str) -> None: ...

    @abstractmethod
    def emit_store(self, variable: str) -> None: ...

    @abstractmethod
    def emit_add(self) -> None: ...

    @abstractmethod
    def emit_subtract(self) -> None: ...

    @abstractmethod
    def emit_return(self) -> None: ...


class StackMachineCodeGenerator(CodeGenerator):
    """Subsystem class: code for a stack machine. The values wait on a stack, and each
    instruction takes its operands from the top of it."""

    def emit_push_constant(self, value: int) -> None:
        self.output.put(f"PUSH {value}")

    def emit_load(self, variable: str) -> None:
        self.output.put(f"LOAD {variable}")

    def emit_store(self, variable: str) -> None:
        self.output.put(f"STORE {variable}")

    def emit_add(self) -> None:
        self.output.put("ADD")

    def emit_subtract(self) -> None:
        self.output.put("SUB")

    def emit_return(self) -> None:
        self.output.put("RETURN")


class RiscCodeGenerator(CodeGenerator):
    """Subsystem class: code for a RISC machine, which keeps values in registers. Each
    result goes into a new register.

    This is the generator GoF's `Compiler::Compile` uses (p. 191).
    """

    def __init__(self, output: BytecodeStream) -> None:
        super().__init__(output)
        self._registers: list[str] = []
        self._next_register = 0

    def _allocate(self) -> str:
        register = f"R{self._next_register}"
        self._next_register += 1
        self._registers.append(register)
        return register

    def emit_push_constant(self, value: int) -> None:
        self.output.put(f"LOADI {self._allocate()}, {value}")

    def emit_load(self, variable: str) -> None:
        self.output.put(f"LOAD {self._allocate()}, {variable}")

    def emit_store(self, variable: str) -> None:
        self.output.put(f"STORE {variable}, {self._registers.pop()}")

    def emit_add(self) -> None:
        self._emit_binary("ADD")

    def emit_subtract(self) -> None:
        self._emit_binary("SUB")

    def _emit_binary(self, mnemonic: str) -> None:
        right = self._registers.pop()
        left = self._registers.pop()
        self.output.put(f"{mnemonic} {self._allocate()}, {left}, {right}")

    def emit_return(self) -> None:
        self.output.put(f"RET {self._registers.pop()}")
