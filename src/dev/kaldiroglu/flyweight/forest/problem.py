"""The forest without the pattern: every tree owns everything about itself.

A tree has five attributes, and three of them (name, color and texture) are the same for
every tree of the same kind. Ten thousand trees of two kinds hold ten thousand textures.

The numbers are smaller than a real game's. Ten thousand trees that each hold a megabyte
would be ten gigabytes, which does not fit in a demo, and an example that cannot be run is
an example nobody checks.
"""

from collections.abc import Iterator
from dataclasses import dataclass

TREES_PER_KIND = 5_000
TEXTURE_BYTES = 4_096


class TextureLoader:
    """Stands in for the code that reads a texture from disk, and counts how often it runs.

    The count is the argument of this example: "ten thousand loads became two" is a
    number a test can check, and "it uses less memory" is not.
    """

    def __init__(self) -> None:
        self.load_count = 0
        self.bytes_loaded = 0

    def load(self, source: bytes) -> bytearray:
        """Copies the source bytes, as a loader that reads the file again would."""
        self.load_count += 1
        self.bytes_loaded += len(source)
        return bytearray(source)

    def reset(self) -> None:
        self.load_count = 0
        self.bytes_loaded = 0


texture_loader = TextureLoader()
"""The one loader every tree of this stage uses."""


@dataclass(frozen=True, slots=True, eq=False)
class Tree:
    """A tree that owns everything about itself: its position, its kind and its texture.

    The texture is this tree's own copy. Ten thousand oaks are ten thousand copies of
    "Oak", of "Green" and of the texture.
    """

    x: int
    y: int
    name: str
    color: str
    texture: bytearray

    def draw(self) -> None:
        print(f"Drawing {self.color} {self.name} at ({self.x},{self.y}) "
              f"with {len(self.texture)} texture bytes")


class Forest:
    """A forest of trees that own everything. Each `plant` loads a whole texture."""

    def __init__(self) -> None:
        self._trees: list[Tree] = []

    def plant(self, x: int, y: int, name: str, color: str, texture: bytes) -> None:
        self._trees.append(Tree(x, y, name, color, texture_loader.load(texture)))

    def render(self) -> None:
        for tree in self._trees:
            tree.draw()

    def __len__(self) -> int:
        return len(self._trees)

    def __iter__(self) -> Iterator[Tree]:
        return iter(self._trees)

    @property
    def kinds(self) -> int:
        """How many kinds of tree the forest has: the distinct name and color pairs."""
        return len({(tree.name, tree.color) for tree in self._trees})

    @property
    def texture_bytes(self) -> int:
        """The texture bytes the forest holds: the number the solution has to beat."""
        return sum(len(tree.texture) for tree in self._trees)


def plant_the_forest() -> None:
    """Without the pattern: two kinds of tree, and every tree loads its own texture."""
    texture_loader.reset()
    forest = Forest()

    oak_texture = bytes(TEXTURE_BYTES)
    pine_texture = bytes(TEXTURE_BYTES)

    for i in range(TREES_PER_KIND):
        forest.plant(i, i, "Oak", "Green", oak_texture)
        forest.plant(i, -i, "Pine", "DarkGreen", pine_texture)

    print(f"Trees planted        : {len(forest)}")
    print(f"Distinct kinds       : {forest.kinds}")
    print(f"Textures loaded      : {texture_loader.load_count}")
    print(f"Texture bytes held   : {forest.texture_bytes:,}")
    print()
    print("Two kinds of tree, and every one of them paid for its own texture.")
