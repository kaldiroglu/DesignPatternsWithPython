"""Stage three with the quick fix: the list is copied when the game saves and again when it
loads.

Two lines differ from `copying`: the copy in `Game.checkpoint` and the copy in
`Player.restore_from`. Each one is now `copy.deepcopy`, which copies the list as well.

- Without the copy when saving, the save and the player hold one list, so what the player
  drops after the save is gone from the save too.
- Without the copy when loading, the player takes the save's own list, so what it picks up
  after the load goes into the save too.

The checkpoint is still a whole `Player`, so the game can still read and change it.
Copying the list does not fix that.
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
        """Takes the values back from a copy, and copies the list again."""
        vars(self).update(copy.deepcopy(vars(checkpoint)))

    def __str__(self) -> str:
        return described(self._health, self._position, self._inventory)


class Game:
    """The game keeps a copy of the player, as before, with its own copy of the list."""

    _checkpoint: Player

    def checkpoint(self, player: Player) -> None:
        self._checkpoint = copy.deepcopy(player)

    def load(self, player: Player) -> None:
        player.restore_from(self._checkpoint)

    def load_screen(self) -> str:
        """The load screen: the game reads the save, because the save is a whole `Player`."""
        return f"Saved game: {self._checkpoint}"


def quick_fix() -> None:
    """The quick fix: loading gives back the sword and shield, and a later key stays out.

    The key is picked up after the load, and the save does not change.
    """
    player = Player()
    game = Game()
    reach_the_bridge(player)
    game.checkpoint(player)
    die_in_the_cave(player)

    game.load(player)
    print(f"After loading:          {player}")

    player.pick_up("key")
    print(f"After picking up a key: {player}")
    print(f"The save still holds:   {game.load_screen()}")
