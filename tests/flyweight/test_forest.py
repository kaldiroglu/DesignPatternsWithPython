"""The forest without sharing and with it: ten thousand trees load ten thousand textures,
then two.
"""

import inspect
from typing import get_type_hints

from printed import by

from dev.kaldiroglu.flyweight.forest import problem, solution
from dev.kaldiroglu.flyweight.forest.solution import Forest, TextureLoader, TreeFactory

TEXTURE = 4_096
PER_KIND = 5_000


def problem_forest() -> problem.Forest:
    problem.texture_loader.reset()
    forest = problem.Forest()
    oak = bytes(TEXTURE)
    pine = bytes(TEXTURE)
    for i in range(PER_KIND):
        forest.plant(i, i, "Oak", "Green", oak)
        forest.plant(i, -i, "Pine", "DarkGreen", pine)
    return forest


def solution_forest(loader: TextureLoader) -> Forest:
    forest = Forest(TreeFactory(loader))
    for i in range(PER_KIND):
        forest.plant(i, i, "Oak", "Green")
        forest.plant(i, -i, "Pine", "DarkGreen")
    return forest


# ------------------------------------------------------------------ the problem


def test_without_sharing_every_tree_loads_its_own_texture() -> None:
    """without sharing, every tree loads its own texture: two kinds of tree, ten thousand
    loads, and ten thousand texture objects held"""
    forest = problem_forest()

    assert len(forest) == 2 * PER_KIND
    assert forest.kinds == 2
    assert problem.texture_loader.load_count == len(forest)
    assert forest.texture_bytes == len(forest) * TEXTURE
    assert len({id(tree.texture) for tree in forest}) == len(forest)


# ------------------------------------------------------------------ the solution


def test_with_sharing_a_texture_is_loaded_once_per_kind() -> None:
    """with sharing, a texture is loaded once for each kind: ten thousand trees, two
    loads, 8 KB and not 40 MB"""
    loader = TextureLoader(TEXTURE)
    forest = solution_forest(loader)

    assert len(forest) == 2 * PER_KIND
    assert forest.distinct_types == 2
    assert loader.load_count == forest.distinct_types
    assert forest.texture_bytes == forest.distinct_types * TEXTURE


def test_every_tree_of_a_kind_holds_the_same_tree_type() -> None:
    """every tree of a kind holds the same TreeType object"""
    factory = TreeFactory(TextureLoader(TEXTURE))

    first = factory.get_type("Oak", "Green")
    second = factory.get_type("Oak", "Green")

    assert first is second
    assert factory.requests == 2
    assert len(factory) == 1


def test_ten_thousand_trees_hold_two_type_objects() -> None:
    """the trees of the run hold two TreeType objects between them, counted from the
    trees"""
    forest = solution_forest(TextureLoader(TEXTURE))

    assert len({id(tree.tree_type) for tree in forest}) == 2


def test_the_key_covers_the_whole_intrinsic_state() -> None:
    """color is part of the key, so a red oak is a different kind"""
    factory = TreeFactory(TextureLoader(TEXTURE))

    green = factory.get_type("Oak", "Green")
    autumn = factory.get_type("Oak", "Red")

    assert len(factory) == 2
    assert green.color == "Green"
    assert autumn.color == "Red"


def test_the_factory_loads_the_texture() -> None:
    """the factory loads the texture, so a caller cannot pass one: get_type takes the name
    and the color, both strings, and nothing else"""
    parameters = list(inspect.signature(TreeFactory.get_type).parameters)
    hints = get_type_hints(TreeFactory.get_type)

    assert parameters == ["self", "name", "color"]
    assert hints == {"name": str, "color": str, "return": solution.TreeType}


def test_each_load_names_the_kind_that_needed_it() -> None:
    """a texture is loaded for each kind, and the loader records which kind"""
    loader = TextureLoader(TEXTURE)
    forest = Forest(TreeFactory(loader))

    forest.plant(0, 0, "Oak", "Green")
    forest.plant(1, 1, "Oak", "Green")
    forest.plant(2, 2, "Pine", "DarkGreen")

    assert loader.loaded_kinds == ("Oak", "Pine")


def test_a_tree_draws_its_type_at_its_own_position() -> None:
    """a tree passes its position to the shared type, so two trees draw at two places"""
    forest = Forest(TreeFactory(TextureLoader(TEXTURE)))
    forest.plant(3, 4, "Oak", "Green")
    forest.plant(5, -6, "Oak", "Green")

    assert by(forest.render) == [
        "Drawing Green Oak at (3,4) with 4096 texture bytes",
        "Drawing Green Oak at (5,-6) with 4096 texture bytes",
    ]


# ------------------------------------------------------------------ the runs


def test_the_problem_run() -> None:
    """the forest-problem run prints 10,000 trees, 2 kinds, 10,000 loads and 40,960,000
    bytes"""
    assert by(problem.plant_the_forest) == [
        "Trees planted        : 10000",
        "Distinct kinds       : 2",
        "Textures loaded      : 10000",
        "Texture bytes held   : 40,960,000",
        "",
        "Two kinds of tree, and every one of them paid for its own texture.",
    ]


def test_the_solution_run() -> None:
    """the forest run prints the same 10,000 trees, 2 types, 2 loads and 8,192 bytes"""
    assert by(solution.plant_the_forest) == [
        "Trees planted        : 10000",
        "Distinct TreeTypes   : 2",
        "Textures loaded      : 2",
        "Texture bytes held   : 8,192",
        "",
        "The same 10000 trees are on screen. Two textures are in memory.",
    ]
