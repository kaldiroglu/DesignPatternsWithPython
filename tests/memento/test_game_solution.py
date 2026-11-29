"""The game checkpoint as a memento: `Player` is the Originator, `Player.Checkpoint` the
Memento and `Game` the Caretaker.
"""

import re
from dataclasses import FrozenInstanceError, fields

import pytest
from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.memento.game import copying, setters, solution
from dev.kaldiroglu.memento.game.common import die_in_the_cave, reach_the_bridge
from dev.kaldiroglu.memento.game.solution import Game, Player


def public_setters_of(cls: type) -> list[str]:
    """The public names a class declares that set a value: a property with a setter, or a
    method whose name starts with `set_`.
    """
    return sorted(name for name, member in vars(cls).items()
                  if not name.startswith("_")
                  and ((isinstance(member, property) and member.fset is not None)
                       or (callable(member) and name.startswith("set_"))))


def test_the_promise_is_kept() -> None:
    """loading gives back exactly what the player had: health 100, the bridge, a sword and
    a shield
    """
    player = Player()
    game = Game()
    reach_the_bridge(player)
    game.checkpoint(player)
    die_in_the_cave(player)
    game.load_latest(player)

    assert str(player) == "health 100, at bridge, carrying [sword, shield]"
    assert len(game) == 1


def test_a_checkpoint_does_not_change() -> None:
    """a checkpoint can be loaded twice, because nothing the player does changes it: its
    inventory is a tuple, not the player's list
    """
    player = Player()
    player.pick_up("sword")
    checkpoint = player.save()

    player.pick_up("shield")
    player.load(checkpoint)
    player.pick_up("potion")
    player.load(checkpoint)

    assert str(player) == "health 100, at start, carrying [sword]"
    assert type(checkpoint._inventory) is tuple


def test_the_checkpoint_is_closed() -> None:
    """the checkpoint's attributes all start with an underscore, it has no public name of
    its own, it is frozen, and its repr does not show what it holds
    """
    names = sorted(field.name for field in fields(Player.Checkpoint))
    assert names == ["_health", "_inventory", "_position"]
    assert [name for name in vars(Player.Checkpoint) if not name.startswith("_")] == []

    player = Player()
    player.pick_up("sword")
    checkpoint = player.save()
    with pytest.raises(FrozenInstanceError):
        checkpoint._health = 999  # type: ignore[misc]
    # The default repr ends with the object's address, and an address can hold "100".
    shown = re.sub(r" at 0x[0-9a-f]+", "", repr(checkpoint))
    assert "sword" not in shown
    assert "100" not in shown
    assert player.save() != player.save(), "== does not compare what two saves hold"


def test_only_the_player_makes_and_reads_a_checkpoint() -> None:
    """only `Player.save` makes a checkpoint, and the game never reads what is inside one"""
    module = tidy_code_of(solution.Player) + tidy_code_of(solution.Game)
    assert count_of(module, "Checkpoint(") == 1
    assert count_of(tidy_code_of(Player.save), "Checkpoint(") == 1

    game = tidy_code_of(Game)
    for name in ("_health", "_position", "_inventory", "Checkpoint("):
        assert name not in game, name


def test_public_setters() -> None:
    """something that sets a value from outside: yes in stage one, no in stage three, no
    with the memento
    """
    assert public_setters_of(setters.Player) != []
    assert public_setters_of(copying.Player) == []
    assert public_setters_of(Player) == []


def test_health_has_no_public_name() -> None:
    """health: `take_damage` lowers it, and `Player` has no public name with health in it"""
    player = Player()
    player.take_damage(30)

    assert str(player).startswith("health 70,")
    assert [name for name in dir(Player)
            if "health" in name.lower() and not name.startswith("_")] == []


def test_three_ways_run() -> None:
    """the same play three ways: only the memento keeps the promise and the rules"""
    assert by(solution.three_ways) == [
        "Stage one, after loading:   health 100, at bridge, carrying [sword, shield]",
        "  and anyone may now write: health 999, at bridge, carrying [sword, shield]",
        "Stage three, after loading: health 100, at bridge, carrying [shield, potion]",
        "Memento, after loading:     health 100, at bridge, carrying [sword, shield]",
    ]
