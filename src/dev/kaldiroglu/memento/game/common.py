"""What every stage of the game shares: the play, and how a player is printed.

The play is the same in every stage. The player picks up a sword and a shield and reaches
the bridge, and the game saves. Then the player drops the sword, picks up a potion, walks
into the cave and takes 100 damage, and the game loads.
"""

from collections.abc import Iterable
from typing import Protocol


class Playable(Protocol):
    """What the play asks of a player. Every stage's `Player` has these four methods."""

    def take_damage(self, amount: int) -> None: ...

    def move_to(self, place: str) -> None: ...

    def pick_up(self, item: str) -> None: ...

    def drop(self, item: str) -> None: ...


def reach_the_bridge(player: Playable) -> None:
    """The play before the checkpoint: a sword, a shield, and the bridge."""
    player.pick_up("sword")
    player.pick_up("shield")
    player.move_to("bridge")


def die_in_the_cave(player: Playable) -> None:
    """The play after the checkpoint: the sword is dropped, a potion picked up, and the
    player dies in the cave.
    """
    player.drop("sword")
    player.pick_up("potion")
    player.move_to("cave")
    player.take_damage(100)


def described(health: int, position: str, inventory: Iterable[str]) -> str:
    """A player as the slides print it: `health 100, at bridge, carrying [sword, shield]`."""
    return f"health {health}, at {position}, carrying [{', '.join(inventory)}]"
