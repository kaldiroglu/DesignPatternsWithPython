*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Flyweight — the homework solutions

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Worked solutions for the three Flyweight homework problems. Each one turns on a decision
you have to make yourself, so try them before you read them.

## The modules

| Module | Homework | The decision | What the code shows |
|---|---|---|---|
| `tiles` | 1 | Where a tile's artwork is loaded | 250,000 squares, 5 tiles, 5 loads |
| `log` | 2 | What goes in the key | 30,000 log lines, 3 sources |
| `particles` | 3 | What to do with the state that cannot be shared | 1,000,000 particles, 4 types, no object per particle |

## Homework 1 — a tile map

![A tile map](uml/Flyweight%20-%20Tile%20Map%20(Homework)%20-%20Class%20Diagram.png)

A 500 by 500 map from five kinds of ground, each with 64 KB of artwork.

The decision is where the sprite is loaded. If `TileFactory.get` took the sprite, it would
have to key on it or ignore it, and ignoring it is how a winter texture is drawn as a
summer one with nothing in the log. The factory loads the sprite itself, from the terrain,
so `get` takes a terrain and a cost and nothing else.

A square of `GameMap` holds a reference to a shared `Tile`, and `game_map[row, column]`
reads it. The tests count 5 tile objects among the 250,000 squares and 5 loads, and a map
2,500 times larger holds the same sprite bytes.

## Homework 2 — a logger

![Log sources](uml/Flyweight%20-%20Log%20Sources%20(Homework)%20-%20Class%20Diagram.png)

Many log lines from a few call sites.

The decision is what goes in the key. With the class name alone as the key, a line from
`save()` would carry the source of `load()`, and the log would name the wrong method. The
intrinsic state is the whole call site: the logger, the class, the method and the file.
`LogSourceRegistry` keys on all four, under a lock, because logging happens on many
threads.

A `LogEvent` holds the shared `LogSource`, the time, the level and the message. The
clock is passed to the `Logger`, so the tests fix the time. 30,000 lines from 3 call sites
hold 3 source objects.

## Homework 3 — a particle system

![Particles](uml/Flyweight%20-%20Particles%20(Homework)%20-%20Class%20Diagram.png)

A million particles of four kinds. A particle's position and speed change in every frame.

The decision is what to do with the state that cannot be shared. It changes all the time,
so it can be neither shared nor frozen. The answer is not to drop the pattern, but to see
that this state does not need to be objects at all. `ParticleSystem` keeps it in parallel
arrays of numbers, `array("d")` and `array("q")`, which hold no object per particle. The
only objects the particles hold are their four `ParticleType`s, and a test counts them.

The solution goes one step further, the one GoF describe in the Consequences (p. 200):
"The greatest savings occur when the objects use substantial quantities of both intrinsic
and extrinsic state, and the extrinsic state can be computed rather than stored." The
arrays hold where each particle started, how fast it moved, and the frame it was created
in. `tick` moves the clock on by one frame, and `position_of` computes the position in the
current frame from the start, the age and the type's `fall_per_frame`. A test checks that
the computed position is where the particle gets by moving one frame at a time.

Gravity reads the mass from the shared type, so a heavier particle falls faster with no
copy of the mass on the particle. Expiry reads the lifetime from the type the same way.

## What to hand in

1. The flyweight, the factory and a client, with the flyweight holding no extrinsic state
   and no setters.
2. A test that counts: occurrences against objects. A number, not an adjective.
3. One sentence that names what you decided was intrinsic, and why.
4. The check: find something in your own code called a cache or a pool, and say which it
   is. If two holders at once would be a bug, it is not a flyweight.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `hw-tiles` | `tiles.five_kinds_of_ground` | 250,000 squares, 5 tiles, 5 sprites, 327,680 bytes, and the cost of row 0 |
| `hw-log` | `log.three_call_sites` | 30,000 lines, 3 call sites, 3 source objects, and the first line |
| `hw-particles` | `particles.a_million_particles` | 1,000,000 particles, 4 types, 65,536 sprite bytes, particle 0 after 60 frames, 500,000 expired |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/flyweight/test_homework.py
uv run python -m dev.kaldiroglu.flyweight hw-tiles
uv run python -m dev.kaldiroglu.flyweight hw-log
uv run python -m dev.kaldiroglu.flyweight hw-particles
```
