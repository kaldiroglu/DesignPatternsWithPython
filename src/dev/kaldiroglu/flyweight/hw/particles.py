"""Homework 3, a particle system: a million particles of four kinds.

| GoF role          | Class             |
|-------------------|-------------------|
| ConcreteFlyweight | `ParticleType`    |
| FlyweightFactory  | `ParticleFactory` |
| Client            | `ParticleSystem`  |

The decision is what to do with the state that cannot be shared. A particle's position and
speed change every frame, so they can be neither shared nor frozen. They do not need to be
objects either. `ParticleSystem` keeps them in parallel arrays of numbers, so a million
particles are not a million objects: only their four kinds are.

It goes one step further, the one GoF describe in the Consequences (p. 200): "The greatest
savings occur when the objects use substantial quantities of both intrinsic and extrinsic
state, and the extrinsic state can be computed rather than stored." The arrays hold where
each particle started, how fast, and in which frame. A frame only moves the clock on, and
the position in the current frame is computed when it is read, from the start, the age and
the shared mass.
"""

from array import array
from dataclasses import dataclass

PARTICLES = 1_000_000
FRAMES = 60
SPRITE_BYTES = 16 * 1024
GRAVITY = 9.81
SECONDS_PER_FRAME = 0.016

KINDS = (
    ("Spark", "Orange", 0.1, 30),
    ("Smoke", "Gray", 0.02, 120),
    ("Ember", "Red", 0.15, 60),
    ("Ash", "DarkGray", 0.05, 200),
)
"""The four kinds of particle of the run: name, color, mass, and lifetime in frames."""


@dataclass(frozen=True, slots=True, eq=False)
class ParticleType:
    """The ConcreteFlyweight: what a particle is, its sprite, color, mass and lifetime.

    Sharing the kind of particle is easy. The position and the speed change in every
    frame, so they stay outside, in a place this object never sees.
    """

    name: str
    color: str
    mass: float
    lifetime_ticks: int
    sprite: bytes

    @property
    def sprite_bytes(self) -> int:
        return len(self.sprite)

    @property
    def fall_per_frame(self) -> float:
        """How much faster a particle of this kind falls in each frame."""
        return GRAVITY * self.mass * SECONDS_PER_FRAME

    def render(self, x: float, y: float, age: int) -> str:
        """Draws one particle. Everything that varies is passed in."""
        return f"{self.name}({self.color}) at ({x:.1f},{y:.1f}) age {age}/{self.lifetime_ticks}"


class ParticleFactory:
    """The FlyweightFactory: four kinds of particle for a million particles on screen."""

    def __init__(self, sprite_bytes: int) -> None:
        self._sprite_bytes = sprite_bytes
        self._types: dict[tuple[str, str, float, int], ParticleType] = {}
        self.requests = 0

    def get(self, name: str, color: str, mass: float, lifetime_ticks: int) -> ParticleType:
        self.requests += 1
        key = (name, color, mass, lifetime_ticks)
        if (kind := self._types.get(key)) is None:
            kind = self._types[key] = ParticleType(name, color, mass, lifetime_ticks,
                                                   bytes(self._sprite_bytes))
        return kind

    def __len__(self) -> int:
        """How many distinct particle types exist."""
        return len(self._types)

    @property
    def sprite_bytes(self) -> int:
        return sum(kind.sprite_bytes for kind in self._types.values())


class ParticleSystem:
    """The extrinsic state of every particle, in parallel arrays of numbers.

    The plain design gives each particle an object with its position, speed, age and type,
    and a million of those are a million objects. Here the varying state is in five
    `array`s of plain numbers, which hold no object per particle, and a list of references
    to the shared types.

    A frame does not change the arrays. `tick` moves the clock on by one frame, and each
    read works out the particle's state at the current frame. Every frame, a particle's
    downward speed grows by its type's `fall_per_frame`, and then it moves by its speed.
    After `n` frames that is `x0 + n * dx`, and `y0 + n * dy0 - fall * n * (n + 1) / 2`.
    """

    def __init__(self) -> None:
        self._types: list[ParticleType] = []
        self._x = array("d")
        self._y = array("d")
        self._dx = array("d")
        self._dy = array("d")
        self._born = array("q")
        self._frame = 0

    def spawn(self, kind: ParticleType, x: float, y: float, dx: float, dy: float) -> None:
        """Adds a particle at `(x, y)`, moving by `(dx, dy)` in each frame."""
        self._types.append(kind)
        self._x.append(x)
        self._y.append(y)
        self._dx.append(dx)
        self._dy.append(dy)
        self._born.append(self._frame)

    def tick(self) -> None:
        """One frame. Gravity depends on the shared type's mass, which is read, not copied."""
        self._frame += 1

    def age_of(self, index: int) -> int:
        return self._frame - self._born[index]

    def position_of(self, index: int) -> tuple[float, float]:
        frames = self.age_of(index)
        fall = self._types[index].fall_per_frame
        x = self._x[index] + frames * self._dx[index]
        y = self._y[index] + frames * self._dy[index] - fall * frames * (frames + 1) / 2
        return x, y

    def y_of(self, index: int) -> float:
        return self.position_of(index)[1]

    def type_of(self, index: int) -> ParticleType:
        return self._types[index]

    @property
    def expired_count(self) -> int:
        """The particles whose age has reached their type's lifetime."""
        return sum(self._frame - born >= kind.lifetime_ticks
                   for kind, born in zip(self._types, self._born, strict=True))

    def render(self, index: int) -> str:
        x, y = self.position_of(index)
        return self._types[index].render(x, y, self.age_of(index))

    def __len__(self) -> int:
        return len(self._types)


def a_million_particles() -> None:
    """Homework 3: a million particles, four type objects, and sixty frames."""
    factory = ParticleFactory(SPRITE_BYTES)
    system = ParticleSystem()

    for i in range(PARTICLES):
        kind = factory.get(*KINDS[i % len(KINDS)])
        system.spawn(kind, i % 800, i % 600, i % 7 - 3, i % 5 - 2)

    for _ in range(FRAMES):
        system.tick()

    print(f"Particles simulated      : {len(system):,}")
    print(f"Kinds of particle        : {len(KINDS)}")
    print(f"Requests to the factory  : {factory.requests}")
    print(f"ParticleType objects     : {len(factory)}")
    print(f"Sprite bytes held        : {factory.sprite_bytes:,}")
    print(f"Bytes if each particle owned one: {PARTICLES * SPRITE_BYTES:,}")
    print()
    print(f"After {FRAMES} frames, particle 0 : {system.render(0)}")
    print(f"Expired particles        : {system.expired_count:,}")
