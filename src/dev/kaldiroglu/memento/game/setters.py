"""Stage one: the game saves the player by reading every value, and loads it by writing
every value back.

So every value needs a property that any code can read and set. Now any code can write
`player.health = 999`, and the rule "health changes only through damage" is gone. And the
game's save code lists the values one by one, so a value added to the player later is not
saved until someone remembers to add it to the game too.
"""

from dev.kaldiroglu.memento.game.common import described, die_in_the_cave, reach_the_bridge


class Player:
    """A player whose health, position and inventory can be set from outside."""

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

    # The three properties below are here only so that the game can save and load.

    @property
    def health(self) -> int:
        return self._health

    @health.setter
    def health(self, health: int) -> None:
        self._health = health

    @property
    def position(self) -> str:
        return self._position

    @position.setter
    def position(self, position: str) -> None:
        self._position = position

    @property
    def inventory(self) -> tuple[str, ...]:
        return tuple(self._inventory)

    @inventory.setter
    def inventory(self, inventory: tuple[str, ...]) -> None:
        self._inventory = list(inventory)

    def __str__(self) -> str:
        return described(self._health, self._position, self._inventory)


class Game:
    """The game copies the values out of the player, one by one, and writes them back."""

    _saved_health: int
    _saved_position: str
    _saved_inventory: tuple[str, ...]

    def checkpoint(self, player: Player) -> None:
        self._saved_health = player.health
        self._saved_position = player.position
        self._saved_inventory = player.inventory

    def load(self, player: Player) -> None:
        player.health = self._saved_health
        player.position = self._saved_position
        player.inventory = self._saved_inventory


def stage_one() -> None:
    """Stage one: loading is correct, but any code may set the player's health to 999."""
    player = Player()
    game = Game()
    reach_the_bridge(player)
    game.checkpoint(player)
    print(f"At the checkpoint: {player}")

    die_in_the_cave(player)
    print(f"In the cave:       {player}")

    game.load(player)
    print(f"After loading:     {player}")

    player.health = 999
    print(f"Any code may run player.health = 999: {player}")
