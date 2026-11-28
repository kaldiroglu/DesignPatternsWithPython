"""The game checkpoint without the pattern: setters, a player that keeps its saves, and a
copy of the player that shares its list.
"""

import ast
import copy
import inspect

from printed import by, code_of, held_by

from dev.kaldiroglu.memento.game import copy_fix, copying, history, setters
from dev.kaldiroglu.memento.game.common import die_in_the_cave, reach_the_bridge


def public_setters_of(cls: type) -> list[str]:
    """The public names a class declares that set a value: a property with a setter, or a
    method whose name starts with `set_`.
    """
    return sorted(name for name, member in vars(cls).items()
                  if not name.startswith("_")
                  and ((isinstance(member, property) and member.fset is not None)
                       or (callable(member) and name.startswith("set_"))))


def public_names_of(cls: type) -> list[str]:
    """The names a class declares that do not start with an underscore."""
    return sorted(name for name in vars(cls) if not name.startswith("_"))


# Stage one: setters


def _played_and_loaded() -> setters.Player:
    player = setters.Player()
    game = setters.Game()
    reach_the_bridge(player)
    game.checkpoint(player)
    die_in_the_cave(player)
    game.load(player)
    return player


def test_setters_loading_is_correct() -> None:
    """stage one works: loading gives back health 100, the bridge, a sword and a shield"""
    player = _played_and_loaded()

    assert player.health == 100
    assert player.position == "bridge"
    assert player.inventory == ("sword", "shield")


def test_setters_anyone_may_set_health() -> None:
    """any code may now set the health to 999, and the player cannot refuse"""
    player = _played_and_loaded()

    player.health = 999

    assert player.health == 999
    assert public_setters_of(setters.Player) == ["health", "inventory", "position"]


def test_setters_the_game_lists_every_value() -> None:
    """the game keeps one saved value for each value of the player, so a new value in the
    player means a change in the game
    """
    player = setters.Player()
    game = setters.Game()
    game.checkpoint(player)

    player_names = sorted(name.removeprefix("_") for name in vars(player))
    game_names = sorted(name.removeprefix("_saved_") for name in vars(game)
                        if name.startswith("_saved_"))

    assert player_names == ["health", "inventory", "position"]
    assert game_names == player_names


def test_setters_run() -> None:
    """stage one prints the play, then the health set to 999 from outside the player"""
    assert by(setters.stage_one) == [
        "At the checkpoint: health 100, at bridge, carrying [sword, shield]",
        "In the cave:       health 0, at cave, carrying [shield, potion]",
        "After loading:     health 100, at bridge, carrying [sword, shield]",
        "Any code may run player.health = 999: health 999, at bridge, carrying [sword, shield]",
    ]


# Stage two: the player keeps its own checkpoints


def test_history_loading_is_correct() -> None:
    """stage two: loading is correct, and nothing outside sees the values"""
    player = history.Player()
    reach_the_bridge(player)
    player.save_checkpoint()
    die_in_the_cave(player)
    player.load_checkpoint()

    assert str(player) == "health 100, at bridge, carrying [sword, shield]"
    assert public_setters_of(history.Player) == []
    assert not any(isinstance(member, property) or name.startswith("get_")
                   for name, member in vars(history.Player).items())


def test_history_the_player_keeps_the_slots() -> None:
    """the player now also keeps the saves"""
    player = history.Player()
    player.save_checkpoint()

    assert any(isinstance(held, history._Saved) for held in held_by(player))


def test_history_the_game_gets_only_the_last_save() -> None:
    """the game can only say save or load, and loading always gives back the last save"""
    player = history.Player()
    player.move_to("bridge")
    player.save_checkpoint()
    player.move_to("cave")
    player.save_checkpoint()
    player.move_to("tower")

    player.load_checkpoint()
    assert str(player) == "health 100, at cave, carrying []"
    player.load_checkpoint()
    assert str(player) == "health 100, at cave, carrying []"

    methods = {name: member for name, member in vars(history.Player).items()
               if "checkpoint" in name and not name.startswith("_")}
    assert sorted(methods) == ["load_checkpoint", "save_checkpoint"]
    # No argument to choose a save, and no save given back: the game never sees one.
    for method in methods.values():
        signature = inspect.signature(method)
        assert list(signature.parameters) == ["self"]
        assert signature.return_annotation is None


def test_history_run() -> None:
    """stage two prints the play: loading is correct, and the player keeps the saves"""
    assert by(history.stage_two) == [
        "At the checkpoint: health 100, at bridge, carrying [sword, shield]",
        "In the cave:       health 0, at cave, carrying [shield, potion]",
        "After loading:     health 100, at bridge, carrying [sword, shield]",
        "The save slots are a field of Player, not of the game.",
    ]


# Stage three: a copy of the player


def test_copy_the_wrong_inventory() -> None:
    """after loading, the player has health 100 at the bridge, but carries
    [shield, potion], not [sword, shield]
    """
    player = copying.Player()
    game = copying.Game()
    reach_the_bridge(player)
    game.checkpoint(player)
    die_in_the_cave(player)
    game.load(player)

    assert str(player) == "health 100, at bridge, carrying [shield, potion]"


def test_copy_loading_shares_the_list_again() -> None:
    """loading shares the list again: what the player picks up after a load goes into the
    save
    """
    player = copying.Player()
    game = copying.Game()
    player.pick_up("sword")
    game.checkpoint(player)
    game.load(player)
    player.pick_up("key")

    assert game.load_screen() == "Saved game: health 100, at start, carrying [sword, key]"


def test_copy_the_list_is_shared() -> None:
    """a shallow copy shares the list: what the player picks up, the copy picks up too"""
    player = copying.Player()
    copied = copy.copy(player)
    player.pick_up("sword")

    assert str(copied) == "health 100, at start, carrying [sword]"


def test_copy_the_step_table() -> None:
    """step by step: the save's inventory changes with the player's, its health and place
    do not
    """
    player = copying.Player()
    game = copying.Game()
    reach_the_bridge(player)
    game.checkpoint(player)
    assert str(player) == "health 100, at bridge, carrying [sword, shield]"
    assert game.load_screen() == "Saved game: health 100, at bridge, carrying [sword, shield]"

    player.drop("sword")
    player.pick_up("potion")
    assert str(player) == "health 100, at bridge, carrying [shield, potion]"
    assert game.load_screen() == "Saved game: health 100, at bridge, carrying [shield, potion]"

    player.move_to("cave")
    player.take_damage(100)
    assert str(player) == "health 0, at cave, carrying [shield, potion]"
    assert game.load_screen() == "Saved game: health 100, at bridge, carrying [shield, potion]"

    game.load(player)
    assert str(player) == "health 100, at bridge, carrying [shield, potion]"


def test_copy_the_save_can_be_changed() -> None:
    """whoever holds the save can change it: pick_up("potion") on the copy"""
    player = copying.Player()
    player.pick_up("sword")
    player.move_to("bridge")
    checkpoint = copy.copy(player)

    checkpoint.pick_up("potion")

    assert str(checkpoint) == "health 100, at bridge, carrying [sword, potion]"


def test_copy_no_public_setters() -> None:
    """stage three keeps the rules: the player has nothing that sets a value"""
    assert public_setters_of(copying.Player) == []


def test_copy_the_save_is_a_whole_player() -> None:
    """the game keeps a whole Player, so every method of Player works on the save"""
    game = copying.Game()
    game.checkpoint(copying.Player())

    assert type(vars(game)["_checkpoint"]) is copying.Player
    assert inspect.get_annotations(copying.Game)["_checkpoint"] is copying.Player
    assert public_names_of(copying.Player) == [
        "drop", "move_to", "pick_up", "restore_from", "take_damage"]
    assert "__str__" in vars(copying.Player)


def test_copy_the_game_reads_the_save() -> None:
    """the load screen reads the save: health, position and inventory"""
    assert by(copying.read_the_save) == [
        "Saved game: health 100, at bridge, carrying [sword, shield]",
    ]


def test_copy_run() -> None:
    """stage three prints the play: after loading, the player carries [shield, potion]"""
    assert by(copying.stage_three) == [
        "At the checkpoint: health 100, at bridge, carrying [sword, shield]",
        "In the cave:       health 0, at cave, carrying [shield, potion]",
        "After loading:     health 100, at bridge, carrying [shield, potion]",
        "Health and place are back, but the inventory is the one from the cave.",
    ]


# Stage three with the quick fix


def test_copy_fix_run() -> None:
    """the quick fix: loading gives back [sword, shield], and a key picked up after the
    load stays out of the save
    """
    assert by(copy_fix.quick_fix) == [
        "After loading:          health 100, at bridge, carrying [sword, shield]",
        "After picking up a key: health 100, at bridge, carrying [sword, shield, key]",
        "The save still holds:   Saved game: health 100, at bridge, carrying [sword, shield]",
    ]


def _lines_of(cls: type) -> list[str]:
    """The code of a class without comments and docstrings, one statement per line, in
    one layout.
    """
    return ast.unparse(ast.parse(code_of(cls))).splitlines()


def test_copy_fix_is_two_lines() -> None:
    """the fix is two lines: the copy when saving and the copy when loading"""
    changed = []
    for before, after in ((copying.Player, copy_fix.Player), (copying.Game, copy_fix.Game)):
        old, new = _lines_of(before), _lines_of(after)
        assert len(old) == len(new)
        changed += [f"{a.strip()} -> {b.strip()}" for a, b in zip(old, new) if a != b]

    assert changed == [
        "vars(self).update(vars(checkpoint)) -> vars(self).update(copy.deepcopy(vars(checkpoint)))",
        "self._checkpoint = copy.copy(player) -> self._checkpoint = copy.deepcopy(player)",
    ]


def test_copy_fix_the_save_is_still_a_player() -> None:
    """the game can still read and change the save, because it is still a whole Player"""
    game = copy_fix.Game()
    game.checkpoint(copy_fix.Player())

    assert type(vars(game)["_checkpoint"]) is copy_fix.Player
    assert inspect.get_annotations(copy_fix.Game)["_checkpoint"] is copy_fix.Player
