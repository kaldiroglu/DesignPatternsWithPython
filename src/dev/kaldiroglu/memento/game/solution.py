"""The pattern: the player makes its own checkpoint, and the game keeps it without reading it.

`Player.save()` returns a `Player.Checkpoint`: a frozen dataclass that holds the health, the
position and the inventory as a tuple. A tuple cannot change, so nothing the player does
afterwards can reach the save, and the copying bug of stage three cannot happen. Every
attribute of a checkpoint starts with an underscore, and it has no method and no property
of its own. Only `Player.load(checkpoint)` reads it.

The underscore is a convention. It tells other code not to read these names. Python does
not stop that code; a type checker and the people who read the code enforce it. What the
caretaker gets from `Player.Checkpoint` is an object it can keep and pass back, and
nothing else to call: GoF consequence 4 (defining narrow and wide interfaces) says this
can be hard to ensure in some languages.

The class sits inside `Player` because it belongs to the player: its name is public, so
the game can name it in its type hints, but what it holds is the player's business.
"""

from dataclasses import dataclass

from dev.kaldiroglu.memento.game import copying, setters
from dev.kaldiroglu.memento.game.common import described, die_in_the_cave, reach_the_bridge


class Player:
    """The Originator: the player makes its own checkpoint, and loads one."""

    @dataclass(frozen=True, slots=True, repr=False, eq=False)
    class Checkpoint:
        """The Memento. It has underscore attributes only, no repr that shows them, and no
        equality that compares them: the game can keep it and give it back, and that is all.
        """

        _health: int
        _position: str
        _inventory: tuple[str, ...]

    def __init__(self) -> None:
        self._health = 100
        self._position = "start"
        self._inventory: list[str] = []

    def take_damage(self, amount: int) -> None:
        self._health = max(0, self._health - amount)

    def move_to(self, place: str) -> None:
        self._position = place

    def pick_up(self, item: str) -> None:
        self._inventory.append(item)

    def drop(self, item: str) -> None:
        self._inventory.remove(item)

    def save(self) -> Player.Checkpoint:
        return Player.Checkpoint(self._health, self._position, tuple(self._inventory))

    def load(self, checkpoint: Player.Checkpoint) -> None:
        self._health = checkpoint._health
        self._position = checkpoint._position
        self._inventory = list(checkpoint._inventory)

    def __str__(self) -> str:
        return described(self._health, self._position, self._inventory)


class Game:
    """The Caretaker: the game decides when to save and which checkpoint to load, and keeps
    the checkpoints. It never looks inside one.
    """

    def __init__(self) -> None:
        self._checkpoints: list[Player.Checkpoint] = []

    def checkpoint(self, player: Player) -> None:
        self._checkpoints.append(player.save())

    def load_latest(self, player: Player) -> None:
        player.load(self._checkpoints[-1])

    def __len__(self) -> int:
        """The number of checkpoints the game keeps."""
        return len(self._checkpoints)


def three_ways() -> None:
    """The same play through stage one, stage three and the memento."""
    first = setters.Player()
    first_game = setters.Game()
    reach_the_bridge(first)
    first_game.checkpoint(first)
    die_in_the_cave(first)
    first_game.load(first)
    print(f"Stage one, after loading:   {first}")
    first.health = 999
    print(f"  and anyone may now write: {first}")

    third = copying.Player()
    third_game = copying.Game()
    reach_the_bridge(third)
    third_game.checkpoint(third)
    die_in_the_cave(third)
    third_game.load(third)
    print(f"Stage three, after loading: {third}")

    player = Player()
    game = Game()
    reach_the_bridge(player)
    game.checkpoint(player)
    die_in_the_cave(player)
    game.load_latest(player)
    print(f"Memento, after loading:     {player}")
