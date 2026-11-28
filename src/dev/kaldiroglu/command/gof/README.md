*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Command — GoF's own example

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 233-242. A user-interface toolkit has menus, and a menu item has to do
something when it is clicked. Only the application that uses the toolkit knows what.

![GoF's menus](uml/Command%20-%20Menu%20(GoF)%20-%20Class%20Diagram.png)

## The modules

| Module | What is in it |
|---|---|
| `common.py` | `Clipboard`, `Document` and `Application`: the application's side, the Receivers. They know how to open, copy and paste, and nothing about menus. |
| `problem.py` | `MenuItem`, the menu item that knows what it does. |
| `toolkit.py` | The toolkit's side of the pattern: `Command`, `MenuItem`, `Menu`, `MacroCommand` and `SimpleCommand`. It imports nothing from the application. |
| `solution.py` | The application's commands, `PasteCommand` and `OpenCommand`, `sample_report()`, and the runs. |

## Before the pattern — `problem.MenuItem`

A menu item that knows what it does. It imports `Application` and `Document`, matches on
its own label, and has to be edited for every menu entry any application adds. The label is
a string, so `"paste"` instead of `"Paste"` is accepted when the item is made and fails on
the first click.

## After it — `toolkit` and `solution`

| Class | GoF participant | What it does |
|---|---|---|
| `Command` | Command | A protocol with one method, `execute()`, with no arguments |
| `MenuItem` | Invoker | A dataclass with a `label` and a `command`, and runs the command when it is clicked. The command is a public field, so `item.command = ...` gives the item a new job. |
| `Menu` | — | A list of menu items. `click(label)` raises `ValueError` for a label it does not have. |
| `PasteCommand` | ConcreteCommand | Forwards to `Document.paste()` |
| `OpenCommand` | ConcreteCommand | Asks for a name, creates a document, adds it, opens it. A cancelled dialog (`None` or a blank name) opens nothing. |
| `MacroCommand` | ConcreteCommand | A sequence of commands, run in order. `len(macro)` is how many it holds. |
| `SimpleCommand[R]` | ConcreteCommand | GoF's SimpleCommand: a receiver and an action, `SimpleCommand(document, Document.paste)` |

The toolkit classes are in their own module, `toolkit.py`, and a test reads that module's
imports from its syntax tree: none of them comes from `common`. This is GoF's point. The
toolkit could ship in a library written before the application that uses it.

`SimpleCommand` is where the language already is the pattern. GoF need a template class
that holds a receiver and one of its member functions. In Python, `Document.paste` is
already a function that takes the receiver, so one generic dataclass covers every command
that only forwards. It suits commands that take no arguments and cannot be undone. A
command that has to remember something needs a class.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `gof` | `common.show_receivers` | The receivers on their own: open, copy and paste, with no menu |
| `gof-problem` | `problem.click_three_labels` | Open, Copy and Paste through the `match`, and the misspelled `"paste"` failing |
| `gof-paste-command` | `solution.paste_command` | A menu item pastes through its `PasteCommand` |
| `gof-three-commands` | `solution.three_commands` | `OpenCommand` opens a report; a `MacroCommand` of two pastes |
| `gof-simple-command` | `solution.simple_command` | A `SimpleCommand` made from `Document.paste`, and a label the menu does not have |

`sample_report()` builds the report the last three runs start from: opened through a menu
item, with "Hello" typed and copied.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/command/test_menu.py

uv run python -m dev.kaldiroglu.command gof
uv run python -m dev.kaldiroglu.command gof-problem
uv run python -m dev.kaldiroglu.command gof-paste-command
uv run python -m dev.kaldiroglu.command gof-three-commands
uv run python -m dev.kaldiroglu.command gof-simple-command
```
