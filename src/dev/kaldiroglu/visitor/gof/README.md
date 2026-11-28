*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Visitor — GoF's compiler example

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 331–344. A compiler keeps a program as a tree of nodes, and runs
several jobs over it: type checking, code generation and pretty-printing.

The program used here:

```
y = 2
x = y + 1
z = w + x
```

## Before the pattern — `problem.py`

`Node` is an abstract base class with three abstract methods: `type_check`,
`generate_code` and `pretty_print`. Each of the four node classes (`AssignmentNode`,
`VariableRefNode`, `ConstantNode`, `AddNode`) writes all three. So each job is spread over
four classes, and a new job is an edit to `Node` and to all four node classes.

## After it — `solution.py`

![The compiler with visitors](uml/Visitor%20-%20Compiler%20(GoF)%20-%20Class%20Diagram.png)

| Class | GoF role | What it does |
|---|---|---|
| `NodeVisitor` | Visitor | `visit_assignment`, `visit_variable_ref`, `visit_constant`, `visit_add` |
| `TypeCheckingVisitor` | ConcreteVisitor | Reports `w is used before it is assigned` |
| `CodeGeneratingVisitor` | ConcreteVisitor | Code for a stack machine: `PUSH`, `LOAD`, `ADD`, `STORE` |
| `PrettyPrintingVisitor` | ConcreteVisitor | Prints the program back |
| `Node` and the four node classes | Element, ConcreteElement | `accept` only |

The nodes are frozen dataclasses, and each `accept` calls the visit method named after its
class. GoF name the operations the same way: `VisitAssignment`, `VisitVariableReference`.

The visitors walk the tree themselves: a visitor calls `accept` on a node's children. This
is one answer to GoF implementation issue 2 (who is responsible for traversing the object
structure?). The type checker also keeps state between nodes, the variables assigned so
far, so one checker run over the program twice reports the error twice.

Both designs print the same program, the same error and the same code. The `gof-problem`
run adds one line on what it costs.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/visitor/test_compiler.py

uv run python -m dev.kaldiroglu.visitor gof-problem    # before the pattern
uv run python -m dev.kaldiroglu.visitor gof-solution   # with visitors
```
