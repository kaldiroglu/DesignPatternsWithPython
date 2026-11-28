"""Stage two: the player keeps its own checkpoints.

Nothing outside sees the values, and loading is correct. Saving and loading its own state
is the player's job, because only the player knows what it holds. But the player also keeps
every save, which is a second job. The game cannot choose a save or hold one, and three
save slots and an autosave would all be new code in `Player`.
"""

from dataclasses import dataclass

from dev.kaldiroglu.memento.game.common import described, die_in_the_cave, reach_the_bridge


@dataclass(frozen=True)
class _Saved:
    """One save. Only `Player` uses it, so its name starts with an underscore."""

    health: int
    position: str
    inventory: tuple[str, ...]


class Player:
    """A player that saves itself and keeps the saves in a list."""

    def __init__(self) -> None:
        self._health = 100
        self._position = "start"
        self._inventory: list[str] = []
        self._checkpoints: list[_Saved] = []

    def take_damage(self, amount: int) -> None:
        self._health = max(0, self._health - amount)

    def move_to(self, place: str) -> None:
        self._position = place

    def pick_up(self, item: str) -> None:
        self._inventory.append(item)

    def drop(self, item: str) -> None:
        self._inventory.remove(item)

    def save_checkpoint(self) -> None:
        self._checkpoints.append(_Saved(self._health, self._position, tuple(self._inventory)))

    def load_checkpoint(self) -> None:
        """Loads the last save. There is no way to choose another one."""
        saved = self._checkpoints[-1]
        self._health = saved.health
        self._position = saved.position
        self._inventory = list(saved.inventory)

    def __str__(self) -> str:
        return described(self._health, self._position, self._inventory)


def stage_two() -> None:
    """Stage two: loading is correct, and the save slots are part of the player."""
    player = Player()
    reach_the_bridge(player)
    player.save_checkpoint()
    print(f"At the checkpoint: {player}")

    die_in_the_cave(player)
    print(f"In the cave:       {player}")

    player.load_checkpoint()
    print(f"After loading:     {player}")
    print("The save slots are a field of Player, not of the game.")
