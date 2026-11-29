"""The forest with the Flyweight: a tree holds its position and a shared kind of tree.

| GoF role          | Class                       |
|-------------------|-----------------------------|
| Flyweight         | `TreeType`, through `draw(x, y)` |
| ConcreteFlyweight | `TreeType`                  |
| FlyweightFactory  | `TreeFactory`               |
| Client            | `Forest` and its `Tree`s     |

A `TreeType` holds the intrinsic state, what is true of a kind of tree wherever it stands:
its name, its color and its texture. A `Tree` holds the extrinsic state, its position, and
passes it to `TreeType.draw`. The same 10,000 trees are on screen, and two textures are in
memory.
"""

from collections.abc import Iterator
from dataclasses import dataclass

TREES_PER_KIND = 5_000
TEXTURE_BYTES = 4_096


class TextureLoader:
    """Loads a texture for a kind of tree, and records every load so a test can count them.

    It is an object passed to the factory, not one shared object of the module as in the
    problem stage: once loading is the factory's job, a test can give the factory its own
    loader.
    """

    def __init__(self, size: int) -> None:
        self._size = size
        self._loaded: list[str] = []

    def load(self, kind: str) -> bytes:
        self._loaded.append(kind)
        return bytes(self._size)

    @property
    def load_count(self) -> int:
        return len(self._loaded)

    @property
    def loaded_kinds(self) -> tuple[str, ...]:
        """The kind of tree each load was for, in the order of the loads."""
        return tuple(self._loaded)


@dataclass(frozen=True, slots=True, eq=False)
class TreeType:
    """The ConcreteFlyweight: everything that is true of a kind of tree, not of one tree.

    It is frozen, and only `TreeFactory` creates one. The position is not here: `draw`
    receives it, so one object is drawn at ten thousand places without holding any of
    them. `==` is identity, as for every flyweight in this pattern: two trees have the same
    kind only when they hold the same object.
    """

    name: str
    color: str
    texture: bytes

    def draw(self, x: int, y: int) -> None:
        """Draws this kind of tree at a position the caller passes: the extrinsic state."""
        print(f"Drawing {self.color} {self.name} at ({x},{y}) "
              f"with {len(self.texture)} texture bytes")

    @property
    def texture_bytes(self) -> int:
        return len(self.texture)


class TreeFactory:
    """The FlyweightFactory: gives back the `TreeType` for a kind of tree, and creates it
    the first time it is asked.

    The key names the whole intrinsic state, the name and the color. The texture is loaded
    here, from the kind, so a caller cannot pass one. A factory that took a texture and
    kept the first one it was given would give a summer texture to a caller that asked for
    a winter one, and say nothing.
    """

    def __init__(self, loader: TextureLoader) -> None:
        self._loader = loader
        self._types: dict[tuple[str, str], TreeType] = {}
        self.requests = 0

    def get_type(self, name: str, color: str) -> TreeType:
        """Returns the shared type for this kind of tree, and loads its texture at most
        once."""
        self.requests += 1
        key = (name, color)
        if (tree_type := self._types.get(key)) is None:
            tree_type = self._types[key] = TreeType(name, color, self._loader.load(name))
        return tree_type

    def __len__(self) -> int:
        """How many distinct tree types exist."""
        return len(self._types)

    @property
    def texture_bytes(self) -> int:
        """The texture bytes of the whole forest, however many trees it has."""
        return sum(tree_type.texture_bytes for tree_type in self._types.values())


@dataclass(frozen=True, slots=True)
class Tree:
    """One tree in the forest: a position, and the kind of tree it is.

    Three attributes where the problem's tree had five. The two it dropped are the two
    that were the same on every tree of one kind.
    """

    x: int
    y: int
    tree_type: TreeType

    def draw(self) -> None:
        """Passes this tree's position, the extrinsic state, to the shared flyweight."""
        self.tree_type.draw(self.x, self.y)


class Forest:
    """A forest whose trees know where they are, and nothing else."""

    def __init__(self, factory: TreeFactory) -> None:
        self._factory = factory
        self._trees: list[Tree] = []

    def plant(self, x: int, y: int, name: str, color: str) -> None:
        self._trees.append(Tree(x, y, self._factory.get_type(name, color)))

    def render(self) -> None:
        for tree in self._trees:
            tree.draw()

    def __len__(self) -> int:
        return len(self._trees)

    def __iter__(self) -> Iterator[Tree]:
        return iter(self._trees)

    @property
    def distinct_types(self) -> int:
        return len(self._factory)

    @property
    def texture_bytes(self) -> int:
        return self._factory.texture_bytes


def plant_the_forest() -> None:
    """With the Flyweight: the same forest, planted through a factory, and two textures."""
    loader = TextureLoader(TEXTURE_BYTES)
    forest = Forest(TreeFactory(loader))

    for i in range(TREES_PER_KIND):
        forest.plant(i, i, "Oak", "Green")
        forest.plant(i, -i, "Pine", "DarkGreen")

    print(f"Trees planted        : {len(forest)}")
    print(f"Distinct TreeTypes   : {forest.distinct_types}")
    print(f"Textures loaded      : {loader.load_count}")
    print(f"Texture bytes held   : {forest.texture_bytes:,}")
    print()
    print(f"The same {len(forest)} trees are on screen. Two textures are in memory.")
