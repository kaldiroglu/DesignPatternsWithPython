*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Visitor — the homework solutions

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Worked solutions for the three Visitor homework problems, one module each.

## Homework 1: print accounts to an output that is passed in — `account_print.py`

The homework asks: a bank has checking, savings and loan accounts. Print them all to an
output that is passed in. Who owns the output?

The printer visitor owns it. Each printer is created with a text stream, such as
`sys.stdout` or an `io.StringIO`, and writes one line per account to it. The account
classes do not print, and a new format is a new visitor.

| Name | Role |
|---|---|
| `Account` | Element: `owner` and `accept(visitor)` |
| `CheckingAccount`, `SavingsAccount`, `LoanAccount` | ConcreteElement, as frozen dataclasses |
| `AccountVisitor` | Visitor: one method for each kind of account |
| `TextPrinter`, `HtmlPrinter` | ConcreteVisitor, each given its output |
| `text_then_html` | The run: three accounts as text, then as HTML |

![Account printing](uml/Visitor%20-%20Account%20Printing%20(Homework)%20-%20Class%20Diagram.png)

## Homework 2: who walks a folder tree? — `file_tree.py`

The homework asks: add up file sizes and list a folder tree with indentation. Who walks the
tree?

The tree walks itself. `Folder.accept` visits the folder, then passes the visitor to each
child, so no visitor has a loop. This is the first answer of GoF implementation issue 2
(who is responsible for traversing the object structure?). A folder is visited twice, on
enter and on leave, so the listing can keep track of the depth.

| Name | Role |
|---|---|
| `Entry` | Element: `name` and `accept(visitor)` |
| `FileEntry` | A file with a size |
| `Folder` | A folder with children; its `accept` does the walking |
| `EntryVisitor` | Visitor: `visit_file`, `enter_folder`, `leave_folder` |
| `ListingVisitor` | Lists the tree with indentation |
| `SizeVisitor` | Adds up the file sizes: 15 for the sample tree |
| `listing_and_size` | The run: both visitors over one tree |

![The folder tree](uml/Visitor%20-%20Folder%20Tree%20(Homework)%20-%20Class%20Diagram.png)

## Homework 3: an expression tree — `expression.py`

The homework asks: evaluate and print `(2 + 3) * -4`. Then add a new kind of node. What
changes?

The value is -20. A new node, `Neg`, was one new class and one new abstract method in
`ExprVisitor`, so every visitor had to write it before it could be created. A new
operation, `DepthCounter`, was one new class and no other change. That is GoF's
trade-off: new operations are easy, new element classes are hard.

| Name | Role |
|---|---|
| `Expr` | Element: `accept(visitor)` |
| `Num`, `Add`, `Mul`, `Neg` | ConcreteElement, as frozen dataclasses |
| `ExprVisitor[R]` | Visitor: one method for each kind of node |
| `Evaluator`, `Printer`, `DepthCounter` | ConcreteVisitor: the value, the text, the depth |
| `three_visitors` | The run: builds `(2 + 3) * -4` and runs the three visitors |

![The expression tree](uml/Visitor%20-%20Expression%20(Homework)%20-%20Class%20Diagram.png)

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/visitor/test_homework.py

uv run python -m dev.kaldiroglu.visitor hw-accountprint
uv run python -m dev.kaldiroglu.visitor hw-filetree
uv run python -m dev.kaldiroglu.visitor hw-expression
```
