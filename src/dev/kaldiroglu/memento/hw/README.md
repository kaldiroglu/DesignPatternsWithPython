*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Memento — the homework solutions

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Worked solutions for the three Memento homework problems, one module each. In each one the
memento is a frozen dataclass inside its originator, with underscore attributes only.

## Homework 1: undo and redo in a text editor — `editor.py`

The homework asks: how do you use the Memento pattern for undo and redo? The answer here
is two stacks of mementos in a caretaker.

- Before every change, `History` saves the current snapshot on the undo stack, and a new
  change clears the redo stack.
- Undo saves the current snapshot on the redo stack, then restores the top of the undo
  stack. Redo does the opposite.
- The snapshot holds the text and the cursor, so undo also puts the cursor back.

| Name | Role |
|---|---|
| `TextEditor` | Originator: a text and a cursor; `save()` and `restore(snapshot)` |
| `TextEditor.Snapshot` | Memento: `_text` and `_cursor`, and nothing to call |
| `History` | Caretaker: the undo and redo stacks, two lists |
| `two_words` | The run: types two words, undoes twice and redoes once |

![The text editor](uml/Memento%20-%20Text%20Editor%20(Homework)%20-%20Class%20Diagram.png)

## Homework 2: roll back a batch of transfers — `rollback.py`

The homework asks: three transfers, and the second fails. How do you put every account
back?

`Batch` takes a memento of every account before the first transfer. If a transfer raises
`ValueError`, it gives every account its memento back. The batch does not need to know how
to reverse a transfer.

| Name | Role |
|---|---|
| `Account` | Originator: `withdraw`, `deposit`, `save()` and `restore(saved)` |
| `Account.Saved` | Memento: the balance, in `_balance` |
| `Batch` | Caretaker: runs the transfers as one unit, and rolls back when one fails |
| `Transfer` | One transfer: a frozen dataclass with `source`, `target` and `amount` |
| `two_batches` | The run: a batch that fails and a batch that succeeds |

![The rollback](uml/Memento%20-%20Rollback%20(Homework)%20-%20Class%20Diagram.png)

## Homework 3: a memento of only what changed — `incremental.py`

The homework asks: a sheet has ten thousand cells, and an edit changes two. What should
one memento hold?

Only the old values of the cells the edit changed. `Sheet.update` returns a `Change` with
those values, and `Sheet.undo(change)` puts them back. This is GoF implementation issue 2
(storing incremental changes). It works because the changes are undone in the reverse
order they were made.

| Name | Role |
|---|---|
| `Sheet` | Originator: the cells; `update(new_values)` returns a `Change`, `undo(change)` takes it back, `sheet["R1C1"]` reads a cell, `len(sheet)` counts the cells |
| `Sheet.Change` | Memento: the old values of the changed cells only; `len(change)` counts them |
| `two_cells` | The run, and the caretaker: edits two cells of a 100 by 100 sheet and undoes the edit |

![The incremental memento](uml/Memento%20-%20Incremental%20Changes%20(Homework)%20-%20Class%20Diagram.png)

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/memento/test_homework.py
uv run python -m dev.kaldiroglu.memento hw-editor
uv run python -m dev.kaldiroglu.memento hw-rollback
uv run python -m dev.kaldiroglu.memento hw-incremental
```
