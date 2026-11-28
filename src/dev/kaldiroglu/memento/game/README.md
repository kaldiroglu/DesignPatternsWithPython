*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Memento — a game checkpoint

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main Memento example. A player has health, a position and an inventory. The game
saves a checkpoint and loads it when the player dies. The promise of the story: loading
gives back exactly what the player had at the checkpoint.

The play used in every stage: pick up a sword and a shield, reach the bridge, save. Drop
the sword, pick up a potion, walk into the cave, take 100 damage. Load.

## The modules

| Module | What is in it |
|---|---|
| `common.py` | The play, `reach_the_bridge()` and `die_in_the_cave()`, and `described()`, which prints a player as `health 100, at bridge, carrying [sword, shield]`. |
| `setters.py` | Stage one: a `Player` with a property that sets each value, and a `Game` that copies the values out and back. |
| `history.py` | Stage two: a `Player` that keeps its own saves. |
| `copying.py` | Stage three: a `Game` that keeps `copy.copy(player)`. |
| `copy_fix.py` | Stage three with the quick fix: `copy.deepcopy` when saving and when loading. |
| `solution.py` | The pattern: `Player`, `Player.Checkpoint` and `Game`. |

The module for stage three is named `copying`, not `copy`, so that it is never confused
with the standard `copy` module that it uses.

![The designs without the pattern](uml/Memento%20-%20Game%20(Problem)%20-%20Class%20Diagram.png)

## The designs without the pattern

| Stage | Module | What it gets right | What it costs |
|---|---|---|---|
| one | `setters.py` | Loading is correct. | A setter for every value: any code can set health to 999. |
| two | `history.py` | Nothing outside sees the values. | The player keeps its own save slots. |
| three | `copying.py` | The game keeps the copies; nothing sets a value from outside. | The copy shares the inventory list with the player, and the game can read and change the save, because it is a whole `Player`. |

**Stage one.** `health`, `position` and `inventory` are properties with a setter, so any
code can write `player.health = 999`. The game keeps one saved value for each value of the
player, so a value added to the player later is not saved until the game is changed too.

**Where stage three fails.** After loading, the player has health 100 and is at the
bridge, but carries `[shield, potion]`: what it had when it died, not `[sword, shield]`.
`copy.copy` makes a new player and copies the attribute values into it. The inventory list
is one of those values, so the copy and the player hold the same list. `restore_from`
copies the values back in the same way, so after a load the player holds the save's own
list.

**The quick fix copies the list twice.** `copy_fix.py` is stage three with two lines
changed: `copy.deepcopy` in `Game.checkpoint` and in `Player.restore_from`. With only the
first one, the player takes the save's own list when it loads, so what it picks up after
the load goes into the save too.

**The design problem stays after that fix.** The checkpoint is a whole `Player`, so the
game can call every method of `Player` on it. `Game.load_screen()` reads the save with
`str()`, and `pick_up` would change it.

## The pattern — `solution.py`

![The pattern](uml/Memento%20-%20Game%20(Solution)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Player` | Originator | `save()` makes a checkpoint; `load(checkpoint)` takes it back |
| `Player.Checkpoint` | Memento | A frozen dataclass with underscore attributes only; the inventory is a tuple |
| `Game` | Caretaker | Keeps the checkpoints and decides which one to load; `len(game)` counts them |

**A tuple, so nothing is shared.** `save()` stores the inventory as a tuple, and
`load` makes a new list from it. A tuple cannot change, so nothing the player does
after the save can reach it. This is how the memento avoids the copying bug of stage
three.

**Underscore names, and nothing to call.** Every attribute of `Player.Checkpoint` starts
with an underscore. It has no method and no property of its own. Its repr does not show
what it holds, it does not compare its contents with `==`, and it is frozen, so assigning
to it raises `FrozenInstanceError`. The game can keep it and give it back, and that is
all.

**The underscore is a convention.** It tells other code not to read these names. Python
does not stop that code: a type checker and the people who read the code enforce it. The
tests check that `Game` reads no attribute of a checkpoint and that only `Player.save`
makes one.

**Why the class is inside `Player`.** It belongs to the player. Its name is public, so the
game can name it in a type hint, `list[Player.Checkpoint]`; what it holds is for the
player only.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `game-problem-setters` | `setters.stage_one` | The play, then the health set to 999 from outside the player |
| `game-problem-history` | `history.stage_two` | The play; loading is correct, and the player keeps the saves |
| `game-problem-copy` | `copying.stage_three` | The play; after loading the player carries `[shield, potion]` |
| `game-problem-copy-fix` | `copy_fix.quick_fix` | Loading gives back `[sword, shield]`, and a key picked up after the load stays out of the save |
| `game-problem-copy-read-the-save` | `copying.read_the_save` | The load screen: the whole save, read by the game |
| `game` | `solution.three_ways` | The same play through stage one, stage three and the memento |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/memento/test_game_problem.py tests/memento/test_game_solution.py

# the designs without the pattern, one stage at a time
uv run python -m dev.kaldiroglu.memento game-problem-setters
uv run python -m dev.kaldiroglu.memento game-problem-history
uv run python -m dev.kaldiroglu.memento game-problem-copy
uv run python -m dev.kaldiroglu.memento game-problem-copy-fix
uv run python -m dev.kaldiroglu.memento game-problem-copy-read-the-save

# the pattern
uv run python -m dev.kaldiroglu.memento game
```
