*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Template Method — GoF's own example

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 325-330. A framework has many applications, and opening a document
is the same steps in all of them: check the file, create the document, add it, open it,
read it.

## The modules

| Module | What is in it |
|---|---|
| `common.py` | `listed()`, which prints a list as `[a, b, c]`. |
| `problem.py` | `DrawApplication` and `SpreadsheetApplication`, each with its own copy of the steps, and the run. |
| `solution.py` | `Application` and `Document`, their subclasses, and the run. |

## Before the pattern — `problem.py`

![Before the pattern](uml/Template%20Method%20-%20Application%20(Problem)%20-%20Class%20Diagram.png)

`DrawApplication` and `SpreadsheetApplication` each write the whole of `open_document`.
The spreadsheet adds a step ("remember the last file") in its own copy, in a place it
chose.

## After it — `solution.py`

![After the pattern](uml/Template%20Method%20-%20Application%20(GoF)%20-%20Class%20Diagram.png)

| Name | GoF participant | What it does |
|---|---|---|
| `Application` | AbstractClass | `open_document` is the template method, marked `@final`. |
| `Application._can_open_document` | primitive operation | Must be written by a subclass. |
| `Application._do_create_document` | factory method | Creates the right kind of document, or returns `None`. |
| `Application._about_to_open_document` | hook | Does nothing by default. |
| `DrawApplication`, `SpreadsheetApplication` | ConcreteClass | The spreadsheet uses the hook. |
| `Document`, `DrawDocument`, `SpreadsheetDocument` | | `do_read` is a primitive operation, and returns what it read. |

GoF implementation issue 1 (using C++ access control) says the template method should not
be overridden and the primitive operations should be called only by it. Python has
neither rule in the language, so the code uses two conventions: `typing.final` on the
template method, which a type checker reports, and a leading underscore on the operations
that subclasses write. `do_read` has no underscore, because `Application`, another class,
calls it.

GoF implementation issue 3 (naming conventions) prefixes these operations with "Do":
`DoCreateDocument`, `DoRead`. The Python names keep that prefix: `_do_create_document`,
`do_read`.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `gof-problem` | `problem.open_two_files` | What each application did, and that the steps are written twice |
| `gof-solution` | `solution.open_two_files` | The same steps, and that the spreadsheet opened 1 document |

The drawing program is also asked to open `budget.sheet`, and it ignores the file.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/template_method/test_application.py
uv run python -m dev.kaldiroglu.template_method gof-problem
uv run python -m dev.kaldiroglu.template_method gof-solution
```
