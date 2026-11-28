*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Tests — Memento

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

66 pytest tests in six test modules, in one flat folder. They check every figure and every
printed line of the Memento examples: the three game designs without the pattern, the
quick fix and the checkpoint memento, GoF's constraint solver before and after the
pattern, the GUI component, the homework, what each run prints, and that the runner starts
every run.

All 66 are **unit tests**: no network, no threads and no files written. Thirteen start the
runner in a separate Python process, as a trainer does in class. The folder runs in under
a second.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_game_problem.py` | 20 | Stage one: loading is correct; any code may set the health to 999, and `health`, `inventory` and `position` are properties with a setter; the game keeps one saved value for each value of the player. Stage two: loading is correct, and nothing sets or reads a value from outside; the player holds its saves; `save_checkpoint` and `load_checkpoint` take no argument and return nothing, and loading gives back the last save. Stage three: after loading the player carries `[shield, potion]`; a key picked up after a load goes into the save; a shallow copy shares the list; the save step by step; the save can be changed; nothing sets a value; the game keeps a whole `Player`; the load screen reads the save. The quick fix: its run, the two changed lines, and the save is still a `Player`. What the five problem runs print. |
| `test_game_solution.py` | 7 | Loading gives back health 100, the bridge, a sword and a shield, and the game keeps one checkpoint. A checkpoint can be loaded twice, and its inventory is a tuple. The checkpoint's attributes are `_health`, `_inventory` and `_position`; it has no public name of its own; it is frozen; its repr shows nothing it holds; `==` does not compare two saves. Only `Player.save` makes a checkpoint, and `Game` reads nothing inside one. Setters: in stage one, not in stage three, not with the memento. `Player` has no public name with "health" in it. What the run prints. |
| `test_constraint_solver.py` | 6 | Before the pattern the bend goes 50, 20, 20; with the memento 50, 20, 50. Two moves undone in reverse order give 50, in the other order 20. The memento's one attribute is `_bend_x`, it has no public name, and it is frozen. What the two gof runs print. |
| `test_gui.py` | 6 | Restore goes back to the saved state; two mementos, and the window can go back to either. The window's public names, and `name` cannot be set. The window holds no memento. The memento holds `_state`, a `GuiComponentState`, has no public name and is frozen; the state is a frozen dataclass. What the run prints. |
| `test_homework.py` | 13 | The editor: undo and redo, a new change clears redo, the cursor is saved. The rollback: a failed batch puts every account back, a batch that succeeds is done. The sheet: an edit of two cells makes a memento of 2 on a sheet of 10,000; undo in reverse order. What the three homework runs print. Each of the three mementos is frozen, with underscore attributes and no public name. |
| `test_runner.py` | 14 | With no name, the runner lists all 12 runs. Each of the 12 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **66** | |

## What "closed" means here

Python has no way to stop one object from reading another object's attributes. A name
that starts with an underscore tells other code not to read it, and a type checker and the
people who read the code enforce that. So the tests check what Python does make true:

- every attribute of a memento starts with an underscore, and the memento declares no
  name without one;
- the memento is a frozen dataclass, so assigning to it raises `FrozenInstanceError`;
- the game's checkpoint prints no value it holds, and `==` does not compare two of them;
- the originator has nothing that sets a value from outside: no property with a setter and
  no `set_` method;
- the caretaker's code reads no attribute of a memento.

## Tests that check the code

These tests check a claim about the code itself, not about its results. Each reads code
with `printed.code_of` or `printed.tidy_code_of`, which leave out comments and docstrings.

- `test_copy_fix_is_two_lines` compares `copying` and `copy_fix`, class by class, and finds
  exactly two changed lines: `copy.copy` became `copy.deepcopy` in `Game.checkpoint`, and
  `Player.restore_from` now copies with `copy.deepcopy`.
- `test_only_the_player_makes_and_reads_a_checkpoint` finds `Checkpoint(` once in the game
  module's two classes, in `Player.save`, and proves that `Game` contains no `_health`, no
  `_position`, no `_inventory` and no `Checkpoint(`.

On 2026-11-29 the second test was tried against two changed copies of `solution.py`, and
it failed as it should, alone in the folder: `_ = self._checkpoints[-1]._health` in
`Game.checkpoint`, and a `Player.Checkpoint(100, "start", ())` made in `Game.load_latest`.
The file was then put back and compared with `cmp`.

The same day each of the two copies in `copy_fix.py` was changed back to the stage three
line, one at a time. Each time `test_copy_fix_run` and `test_copy_fix_is_two_lines` failed
and no other test did: without the copy when loading, the key goes into the save; without
the copy when saving, the player loads `[shield, potion]`. The file was then put back and
compared with `cmp`.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list.
- **Counted from the objects.** "The player holds its saves" and "the window holds no
  memento" are checked with `printed.held_by`, which returns what an object's attributes
  refer to.

## Run it with

```bash
cd "Design Patterns with Python"

# all 66
uv run pytest tests/memento

# one module
uv run pytest tests/memento/test_game_problem.py

# one test
uv run pytest -k test_copy_fix_is_two_lines
```
