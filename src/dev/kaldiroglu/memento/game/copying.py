"""Stage three: the game keeps a copy of the player as its checkpoint.

The game makes the copy with `copy.copy`, and the player takes its values back from a copy
with `restore_from`. The game keeps the copies, so the player has no save slots and no
properties that set its values. Two things go wrong.

- `copy.copy` makes a new player and copies the attribute values into it. The inventory
  list is one of those values, so the copy and the player hold the same list. Whatever the
  player picks up or drops after the checkpoint, the checkpoint picks up or drops too.
  `restore_from` copies the values back in the same way, so after a load the player holds
  the save's own list. Copying the list fixes this: see `copy_fix`.
- The checkpoint is a whole `Player`, so whoever keeps it can call every method of
  `Player` on it: `str()` reads the save, and `pick_up` changes it. Copying the list does
  not fix this.

The module is named `copying` and not `copy`, so that it is never confused with the
standard `copy` module that it uses.
"""

import copy

from dev.kaldiroglu.memento.game.common import described, die_in_the_cave, reach_the_bridge


class Player:
    """A player that can take its values back from a copy of itself."""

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

    def restore_from(self, checkpoint: Player) -> None:
        """Takes the values back from a copy, as `copy.copy` copied them: the list is shared."""
        vars(self).update(vars(checkpoint))

    def __str__(self) -> str:
        return described(self._health, self._position, self._inventory)


class Game:
    """The game keeps a copy of the player."""

    _checkpoint: Player

    def checkpoint(self, player: Player) -> None:
        self._checkpoint = copy.copy(player)

    def load(self, player: Player) -> None:
        player.restore_from(self._checkpoint)

    def load_screen(self) -> str:
        """The load screen: the game reads the save, because the save is a whole `Player`."""
        return f"Saved game: {self._checkpoint}"


def stage_three() -> None:
    """Stage three: after loading, the player carries the inventory from the cave."""
    player = Player()
    game = Game()
    reach_the_bridge(player)
    game.checkpoint(player)
    print(f"At the checkpoint: {player}")

    die_in_the_cave(player)
    print(f"In the cave:       {player}")

    game.load(player)
    print(f"After loading:     {player}")
    print("Health and place are back, but the inventory is the one from the cave.")


def read_the_save() -> None:
    """The game saves at the bridge and shows its load screen: it reads the whole save."""
    player = Player()
    game = Game()
    reach_the_bridge(player)
    game.checkpoint(player)
    print(game.load_screen())
