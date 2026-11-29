*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Facade — GoF's compiler

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

GoF's own example of the pattern (Facade, pp. 185–193). The Intent (p. 185): "Provide a
unified interface to a set of interfaces in a subsystem. Facade defines a higher-level
interface that makes the subsystem easier to use."

A compiler subsystem has a scanner, a parser, a node builder, a parse tree and code
generators. Most clients want none of that: they want to compile some code. `Compiler`
gives them one call. The subsystem stays open to the few clients that need more: GoF
consequence 3 (p. 188) says the pattern "doesn't prevent applications from using subsystem
classes if they need to."

## The modules

| Module | What it holds |
|---|---|
| `parsing` | `Token`, `Scanner` and `Parser` |
| `program` | `ProgramNode`, the node classes, and `ProgramNodeBuilder` |
| `generators` | `BytecodeStream`, `CodeGenerator`, `StackMachineCodeGenerator`, `RiscCodeGenerator` |
| `compiler` | The Facade, `Compiler` |
| `clients` | The source both runs compile, and the two runs |

![GoF's compiler](uml/Facade%20-%20Compiler%20(GoF)%20-%20Class%20Diagram.png)

| GoF role | Name | What it does |
|---|---|---|
| Facade | `Compiler` | `compile` wires a scanner, a builder, a parser and a code generator, and returns the code |
| subsystem classes | `Scanner`, `Token`, `Parser`, `ProgramNodeBuilder`, `ProgramNode`, `CodeGenerator` and its two subclasses, `BytecodeStream` | Do the work; none of them imports the facade |
| Client | `compile_source`, `compile_for_risc` | Ask the facade for code |

The language is small: assignment, addition, subtraction and `return`, one statement on
each line. GoF's sample code names the classes and shows `Compiler::Compile` (p. 191); the
classes here are small enough to run.

## Choices worth seeing

- **`compile` has one optional parameter.** With no code generator it writes stack machine
  code into a new stream. A client that wants the RISC machine passes a
  `RiscCodeGenerator` and gets its stream back. GoF's `Compiler::Compile` always uses the
  RISC generator, and GoF add that the `Compiler` constructor could take a
  `CodeGenerator` parameter when there is more than one target machine (p. 191).
- **The node classes start with an underscore.** Only `ProgramNodeBuilder` creates them,
  so a client of the subsystem never needs their names. This is GoF implementation issue 2
  (public versus private subsystem classes), p. 188: the builder and `ProgramNode` are the
  public part of the subsystem. Python does not stop a caller from using the private part;
  the underscore tells the reader not to.
- **`Scanner.scan()` gives the next token,** as GoF's `Scanner::Scan` does (p. 189).
  The scanner reads the source with one regular expression that has a named group for
  each kind of token.
- **The tests check the facade in both directions.** `compile_source` names no subsystem
  class, and no subsystem module imports the `compiler` module. GoF's Participants (p.
  187) say the subsystem classes "have no knowledge of the facade".

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `gof-compile` | `clients.compile_source` | The source, then its stack machine code |
| `gof-compile-risc` | `clients.compile_for_risc` | The same source, as RISC code |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/facade/test_compiler.py
uv run python -m dev.kaldiroglu.facade gof-compile
uv run python -m dev.kaldiroglu.facade gof-compile-risc
```
