*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Flyweight — a forest

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main example of the Flyweight pattern. A game draws a forest of ten thousand trees of
two kinds, oak and pine. Without the pattern, every tree holds its own copy of its kind's
texture, so ten thousand trees load ten thousand textures. With the pattern, a tree holds
its position and a shared `TreeType`, and two textures are loaded.

GoF's Intent (Flyweight, p. 195): "Use sharing to support large numbers of fine-grained
objects efficiently."

## The modules

| Module | What it holds |
|---|---|
| `problem` | `TextureLoader`, one loader object for the stage, and a `Tree` that owns its name, color and texture |
| `solution` | The Flyweight: `TreeType`, `TreeFactory`, a `Tree` with a position and a type, and `Forest` |

![The forest](uml/Flyweight%20-%20Forest%20-%20Class%20Diagram.png)

## The one idea

The state of an object is split in two:

| | What it is | In the forest |
|---|---|---|
| Intrinsic | True of the thing wherever it appears | the name, the color and the texture of a kind of tree |
| Extrinsic | True of this one appearance only | where the tree stands |

The intrinsic state is stored once and shared. The extrinsic state is passed in as an
argument. A simple test tells them apart: if two trees would need different values in one
attribute, that attribute is extrinsic.

## Without the pattern

`problem.Tree` has five attributes. Three of them, the name, the color and the texture,
are the same on every tree of one kind. `Forest.plant` loads a texture for every tree, as a
loader that reads the file again would, and `TextureLoader` counts the loads. Ten thousand
trees: 10,000 loads and 40,960,000 bytes.

The numbers are smaller than a real game's, so the example runs in a second. A real
texture is closer to a megabyte.

## With the pattern

| GoF role | Class |
|---|---|
| Flyweight, ConcreteFlyweight | `TreeType` |
| FlyweightFactory | `TreeFactory` |
| Client | `Forest`, and the `Tree`s it holds |

- `TreeType` is a frozen dataclass with `name`, `color` and `texture`. `draw(x, y)` takes
  the position, so one object is drawn at five thousand places.
- `TreeFactory.get_type(name, color)` keeps a `dict` from a `(name, color)` pair to its
  `TreeType`, and creates a type the first time it is asked. The key is the whole
  intrinsic state: a red oak is a different kind from a green oak.
- The factory loads the texture itself, from the kind. A factory that took a texture from
  the caller and kept the first one would give a summer texture to a caller that asked for
  a winter one. A test checks that `get_type` takes the name and the color and nothing
  else.
- `Tree` holds `x`, `y` and its `tree_type`: three attributes where the problem had five.

Ten thousand trees: 2 loads and 8,192 bytes. The tests count the type objects the trees
hold: two.

## Choices worth seeing

- **Frozen dataclasses with slots.** A flyweight is shared by thousands of holders, so it
  must not change; `frozen=True` refuses an assignment. `slots=True` gives each object a
  fixed set of attributes and no `__dict__`, so a value stored by mistake on one tree's
  type cannot appear.
- **`==` is identity.** `TreeType` is declared with `eq=False`, so two types are equal
  only when they are the same object. The point of the pattern is that they are, and a
  value `==` would hide whether the sharing happened.
- **`len(factory)`** is the number of flyweights, and `factory.requests` the number of
  times one was asked for.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `forest-problem` | `problem.plant_the_forest` | 10,000 trees, 10,000 loads, 40,960,000 bytes |
| `forest` | `solution.plant_the_forest` | The same 10,000 trees, 2 loads, 8,192 bytes |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/flyweight/test_forest.py
uv run python -m dev.kaldiroglu.flyweight forest-problem
uv run python -m dev.kaldiroglu.flyweight forest
```
