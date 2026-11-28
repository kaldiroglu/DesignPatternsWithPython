*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Chain of Responsibility — GoF's context-sensitive help

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 223–232. The user presses F1 on a control. If the control has its own
help, it shows it. If not, its container answers, and in the end the application does.

## Before the pattern — `problem.py`

One function, `help_for`, knows every control by name and which dialog it sits in. It is
one `match` statement with a case for each name. A control it does not know gets the
editor's general help, and a new button is one more case.

## After it — `solution.py`

![GoF's help classes](uml/Chain%20of%20Responsibility%20-%20Help%20(GoF)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `HelpHandler` | Handler | Has a topic or not, and a successor; `has_help` is a property |
| `Widget` | — | A control; its successor is usually the widget that holds it |
| `Button`, `Dialog` | ConcreteHandler | A dialog's successor is the application |
| `Application` | ConcreteHandler | The end of every chain |

The successor is a link of its own in `HelpHandler`, `_successor`, as in GoF's sample
code. The application is not a widget, so a link that only widgets have could not lead to
it. GoF's own `Widget` keeps a second link, `_parent`, that points to the same object.

![The font button's request](uml/Chain%20of%20Responsibility%20-%20Help%20(GoF)%20-%20Sequence%20Diagram.png)

The sequence diagram follows the font button: it has no help topic, its dialog has none
either, so the request goes up to the editor, which answers.

## A variation — `parent.py`

![Help through the parent](uml/Chain%20of%20Responsibility%20-%20Help%20(Parent)%20-%20Class%20Diagram.png)

GoF implementation issue 1 (implementing the successor chain) gives two choices: define
new links, or use existing links. `solution.py` defines a new link. `parent.py` uses an
existing one.

`parent.Widget` is a frozen dataclass that keeps its parent, the widget that holds it. Two
members follow that one field: the property `path` says where the widget is, and
`handle_help()` passes the request on. No link is added for the chain. The three buttons
get the same help as in `solution.py`, and the tests check that, and that `parent` is the
only field that holds a widget.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `gof-problem` | `problem.help_desk` | The help for four controls, from one `match` |
| `gof-solution` | `solution.help_chain` | Four controls in the chain; the last has no help anywhere |
| `gof-parent` | `parent.buttons_and_paths` | Where each button is, then its help |

The first three controls get the same help in `gof-problem` and `gof-solution`, and the
tests check that.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/chain_of_responsibility/test_help.py \
    tests/chain_of_responsibility/test_parent_link.py

uv run python -m dev.kaldiroglu.chain_of_responsibility gof-problem
uv run python -m dev.kaldiroglu.chain_of_responsibility gof-solution
uv run python -m dev.kaldiroglu.chain_of_responsibility gof-parent
```
