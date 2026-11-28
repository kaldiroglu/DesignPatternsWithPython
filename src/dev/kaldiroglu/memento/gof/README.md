*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Memento — GoF's constraint solver

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 283–291. In a graphics editor, a line connects two boxes, and a
constraint solver keeps the line attached when a box moves. Here the line has one bend.
The solver keeps the bend where it is when it can, and moves it to the middle when a box
passes it. So the line depends on the moves that came before.

Box A is at 0, box B at 100, the bend at 50. B moves 60 to the left, past the bend, and
the bend goes to 20. Then the move is undone.

`common.py` holds `Graphic`, the box, which both designs use.

## Before the pattern — `problem.py`

`MoveCommand.unexecute()` moves B back and solves again. B returns to 100, but the bend
stays at 20, because 20 still lies between the boxes. To put the bend back, the command
would need the solver's `_bend_x`.

## After it — `solution.py`

![GoF's constraint solver](uml/Memento%20-%20Constraint%20Solver%20(GoF)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `ConstraintSolver` | Originator | `create_memento()` and `set_memento(memento)`, with GoF's names |
| `ConstraintSolver.Memento` | Memento | A frozen dataclass with one underscore attribute, `_bend_x`, and nothing to call |
| `MoveCommand` | Caretaker | Takes a memento before the move; on undo moves the box back, gives the memento back and solves |

After undo the bend is at 50 again.

**Two levels of protection, as a convention.** GoF implementation issue 1 (language
support) asks the language for two levels of protection, so that only the originator reads
the memento. Python has a convention instead: a name that starts with an underscore is
not for other code. Nothing stops other code from reading `_bend_x`; the convention and a
type checker keep it out.

**The order of undos matters.** With two moves, the bend is right only when the mementos
are given back in reverse order. A test checks both orders.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `gof-problem` | `problem.undo_by_moving_back` | The bend at the start, after the move and after undo: 50, 20, 20 |
| `gof-solution` | `solution.undo_with_a_memento` | The same three steps: 50, 20, 50 |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/memento/test_constraint_solver.py

uv run python -m dev.kaldiroglu.memento gof-problem
uv run python -m dev.kaldiroglu.memento gof-solution
```
