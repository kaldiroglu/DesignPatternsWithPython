*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Mediator — GoF's font dialog

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 273–282. A font dialog has a list of fonts, a text field and an OK
button. Selecting a font puts its name in the field; OK is enabled only while the field has
text.

## Before the pattern — `problem.py`

The list box holds the entry field, the entry field holds the OK button, and the button
holds the dialog. Setting the field's `text` enables or disables the button: the property
setter does it. The widgets work only in this dialog.

## After it — `solution.py`

![GoF's font dialog](uml/Mediator%20-%20Font%20Dialog%20(GoF)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `DialogDirector` | Mediator | An abstract base class with one abstract method, `widget_changed(widget)` |
| `FontDialogDirector` | ConcreteMediator | Creates the widgets; the dialog's whole behavior is in one method |
| `Widget` | Colleague | Holds its director; `_changed()` reports a change |
| `ListBox`, `EntryField`, `Button` | ConcreteColleague | General widgets that know no other widget |

**Base classes, as in GoF.** GoF's `DialogDirector` and `Widget` are base classes, and the
design taught here shares code by inheritance: every widget gets its director and
`_changed` from `Widget`. So `DialogDirector` is an `abc.ABC`, and a director that does not
write `widget_changed` cannot be created.

**The widget passes itself.** `_changed` calls `widget_changed(self)`, so the director
knows which widget changed. This is GoF implementation issue 2 (Colleague-Mediator
communication).

**One `match` decides.** `widget_changed` is a `match` statement with one case per widget:
`case self.font_list:`. A dotted name in a case is compared with `==`, and a widget has no
`__eq__` of its own, so each case matches one object. A new widget is a new case.

**Typing and setting are two things.** The user calls `type_in`, which reports the change.
The director sets `text`, which does not report it back, so the director is not called
again by its own change.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `gof-problem` | `problem.font_dialog` | Select, clear, type and OK, without a director |
| `gof-solution` | `solution.font_dialog_director` | The same steps with a director, then Cancel |

Both designs give the same field, the same OK button and the same result for the same
steps, and a test checks that.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/mediator/test_font_dialog.py

uv run python -m dev.kaldiroglu.mediator gof-problem
uv run python -m dev.kaldiroglu.mediator gof-solution
```
