*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Memento — a GUI component

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A window has a position and a size. Its whole state is one value, `GuiComponentState`, and
a memento keeps that value so the window can go back to it.

![A GUI component](uml/Memento%20-%20GUI%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `GuiComponent` | Originator | `create_memento()` and `restore(memento)`; `move_to` and `resize` are the only ways to change it |
| `GuiComponent.Memento` | Memento | Holds one `GuiComponentState` in an underscore attribute, `_state`, and has nothing to call |
| `GuiComponentState` | The state | A frozen dataclass: `x`, `y`, `length`, `width` |
| `move_and_undo` | Caretaker | The run: keeps the memento while the window moves and resizes, then gives it back |

**The state is a frozen value.** The window holds one `GuiComponentState`. A move or a
resize makes a new state with `dataclasses.replace`, and nothing changes the old one. So
the memento holds the state itself, without a copy: later changes cannot reach it.

**The caretaker can only keep the memento and pass it back.** The memento is frozen, and
its one attribute starts with an underscore. The underscore tells the caretaker not to read
it; Python does not stop it, and a type checker and the reader enforce it. The window holds
no memento: the run keeps it.

## One run

| Run name | Function | What it prints |
|---|---|---|
| `gui` | `window.move_and_undo` | The window before, after the move and resize, and after undo |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/memento/test_gui.py
uv run python -m dev.kaldiroglu.memento gui
```
