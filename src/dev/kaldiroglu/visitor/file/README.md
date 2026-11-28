*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Visitor — text files and XML files

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A text file must have its format checked, and an XML file must be validated, before either
is read.

![Files](uml/Visitor%20-%20File%20-%20Class%20Diagram.png)

| Module | Design |
|---|---|
| `problem.py` | Each file class has its own check. `operate(files)` tests the type of each file with `isinstance`, and casts every other file to a text file with `typing.cast`. |
| `solution.py` | `File.accept(visitor)`. `Visitor` has `visit_text_file` and `visit_xml_file`. `FileVisitor` holds the two checks, and `AccessVisitor` is a second operation on the same files. |

**The cast checks nothing.** `typing.cast` only tells a type checker what the type is;
Python does not check it when the program runs. So `operate` treats every file that is not
XML as a text file, and a third kind of file fails with `AttributeError`: it has no
`check_format`.

**The name became public.** Before the pattern, the checks are inside the file classes and
read `self._name`. With the pattern, the visitor works from outside the file, so the file
has a public `name`. This is GoF consequence 6 (breaking encapsulation).

**The output changes.** The checks pass four times in five, chosen with `random.random()`,
and each file is a text file or an XML file at random. So `file-problem` and
`file-solution` print something different each time. The tests fix the random numbers.
`file-access` does not choose at random.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/visitor/test_file.py

uv run python -m dev.kaldiroglu.visitor file-problem    # type tests in a function
uv run python -m dev.kaldiroglu.visitor file-solution   # the checks in a visitor
uv run python -m dev.kaldiroglu.visitor file-access     # a second visitor
```
