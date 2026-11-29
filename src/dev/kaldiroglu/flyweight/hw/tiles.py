"""Homework 1, a tile map: a 500 by 500 map from five kinds of ground.

| GoF role          | Class         |
|-------------------|---------------|
| ConcreteFlyweight | `Tile`        |
| FlyweightFactory  | `TileFactory` |
| Client            | `GameMap`     |

The decision is where the artwork is loaded. If `TileFactory.get` took the artwork, it
would have to key on it or ignore it, and ignoring it is how a winter texture is drawn as
a summer one with nothing in the log. The factory loads the artwork itself, so no caller
can pass a wrong one.
"""

from dataclasses import dataclass

TERRAIN = ("Grass", "Water", "Rock", "Sand", "Forest")
COST = (1, 5, 3, 2, 4)
SIZE = 500
SPRITE_BYTES = 64 * 1024


class SpriteLoader:
    """Loads a tile's artwork, and remembers every load so the saving can be counted."""

    def __init__(self, bytes_per_sprite: int) -> None:
        self._bytes_per_sprite = bytes_per_sprite
        self._loaded: list[str] = []

    def load(self, terrain: str) -> bytes:
        self._loaded.append(terrain)
        return bytes(self._bytes_per_sprite)

    @property
    def load_count(self) -> int:
        return len(self._loaded)

    @property
    def loaded_terrains(self) -> tuple[str, ...]:
        return tuple(self._loaded)


@dataclass(frozen=True, slots=True, eq=False)
class Tile:
    """The ConcreteFlyweight: a kind of ground, its artwork, and what it costs to cross.

    A 2000 by 2000 map has four million squares. It does not have four million kinds of
    ground.
    """

    terrain: str
    movement_cost: int
    sprite: bytes

    @property
    def sprite_bytes(self) -> int:
        return len(self.sprite)

    def render(self, row: int, column: int) -> str:
        """Draws the tile at a position the caller passes: the extrinsic state."""
        return f"{self.terrain}@({row},{column})"


class TileFactory:
    """The FlyweightFactory for tiles. It loads the artwork itself, from the terrain."""

    def __init__(self, loader: SpriteLoader) -> None:
        self._loader = loader
        self._tiles: dict[tuple[str, int], Tile] = {}
        self.requests = 0

    def get(self, terrain: str, movement_cost: int) -> Tile:
        self.requests += 1
        key = (terrain, movement_cost)
        if (tile := self._tiles.get(key)) is None:
            tile = self._tiles[key] = Tile(terrain, movement_cost, self._loader.load(terrain))
        return tile

    def __len__(self) -> int:
        """How many distinct tiles exist."""
        return len(self._tiles)

    @property
    def sprite_bytes(self) -> int:
        return sum(tile.sprite_bytes for tile in self._tiles.values())


class GameMap:
    """The map: one reference to a shared `Tile` for each square, and nothing else.

    The map costs one reference per square, whatever the artwork weighs: four million
    references, not four million sprites.
    """

    def __init__(self, rows: int, columns: int, factory: TileFactory) -> None:
        self._squares: list[list[Tile | None]] = [[None] * columns for _ in range(rows)]
        self._factory = factory

    def set(self, row: int, column: int, terrain: str, movement_cost: int) -> None:
        self._squares[row][column] = self._factory.get(terrain, movement_cost)

    def __getitem__(self, square: tuple[int, int]) -> Tile:
        row, column = square
        tile = self._squares[row][column]
        if tile is None:
            raise LookupError(f"square ({row},{column}) has no tile yet")
        return tile

    def row_movement_cost(self, row: int) -> int:
        """The cost of walking a row: read from the shared tiles, and stored nowhere."""
        return sum(self[row, column].movement_cost
                   for column in range(len(self._squares[row])))

    def __len__(self) -> int:
        """How many squares the map has."""
        return len(self._squares) * len(self._squares[0])

    @property
    def distinct_tiles(self) -> int:
        return len(self._factory)


def build_the_map(size: int, factory: TileFactory) -> GameMap:
    """A `size` by `size` map, the kind of each square chosen by its row and column."""
    game_map = GameMap(size, size, factory)
    for row in range(size):
        for column in range(size):
            kind = (row * 7 + column * 13) % len(TERRAIN)
            game_map.set(row, column, TERRAIN[kind], COST[kind])
    return game_map


def five_kinds_of_ground() -> None:
    """Homework 1: a quarter of a million squares, five tiles and five sprites."""
    loader = SpriteLoader(SPRITE_BYTES)
    factory = TileFactory(loader)
    game_map = build_the_map(SIZE, factory)

    print(f"Squares on the map     : {len(game_map):,}")
    print(f"Kinds of ground        : {len(TERRAIN)}")
    print(f"Tile objects allocated : {game_map.distinct_tiles}")
    print(f"Sprites loaded         : {loader.load_count}")
    print(f"Sprite bytes held      : {factory.sprite_bytes:,}")
    print(f"Bytes if each square owned its sprite: {len(game_map) * SPRITE_BYTES:,}")
    print()
    print(f"Walking row 0 costs    : {game_map.row_movement_cost(0)}")
