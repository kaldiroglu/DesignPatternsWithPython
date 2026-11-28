"""GoF implementation issue 3 (how robust is the iterator?). Every outcome the robust run
prints is asserted here, against Python's own collections and the two lists of the example.
"""

from functools import partial
from operator import setitem

import pytest
from printed import by

from dev.kaldiroglu.iterator.robust import walk
from dev.kaldiroglu.iterator.robust.walk import (
    CopyOnWriteList,
    FailFastList,
    changed_after_first,
)


def test_a_fail_fast_list_fails_on_add() -> None:
    """a list that counts its changes fails: adding during the walk raises RuntimeError"""
    counted = FailFastList("ABC")

    assert changed_after_first(counted, partial(counted.append, "D")) == "RuntimeError after [A]"
    assert list(counted) == ["A", "B", "C", "D"]


def test_a_dict_fails_on_remove() -> None:
    """a dict fails: removing a key during the walk raises RuntimeError"""
    letters = {"A": 1, "B": 2, "C": 3}

    assert changed_after_first(letters, partial(letters.pop, "C")).startswith("RuntimeError")
    with pytest.raises(RuntimeError, match="dictionary changed size during iteration"):
        for key in letters:
            letters[key + key] = 0


def test_copy_on_write_ignores_the_change() -> None:
    """a copy-on-write list ignores the change: the walk reads the tuple it started with"""
    snapshot = CopyOnWriteList("ABC")

    assert changed_after_first(snapshot, partial(snapshot.append, "D")) == "no exception, saw [A, B, C]"
    assert list(snapshot) == ["A", "B", "C", "D"]


def test_a_list_never_fails_and_sees_the_change() -> None:
    """a built-in list never fails: the walk reads by index, so it sees D"""
    plain = list("ABC")
    outcome = changed_after_first(plain, partial(plain.append, "D"))

    assert outcome.startswith("no exception")
    assert outcome == "no exception, saw [A, B, C, D]"


def test_replacing_an_element_does_not_fail() -> None:
    """replacing an element is not a change of size: no failure, and the walk sees Z"""
    plain = list("ABC")
    counted = FailFastList("ABC")
    values = {"A": 1, "B": 2, "C": 3}

    assert changed_after_first(plain, partial(setitem, plain, 2, "Z")) == "no exception, saw [A, B, Z]"
    assert changed_after_first(counted, partial(setitem, counted, 2, "Z")) == "no exception, saw [A, B, Z]"
    assert changed_after_first(values, partial(setitem, values, "C", 9)) == "no exception, saw [A, B, C]"


def test_removing_by_building_a_new_list_is_safe() -> None:
    """to remove during a walk, build a new list and put it in place of the old elements"""
    items = list("ABC")

    items[:] = [item for item in items if item != "B"]

    assert items == ["A", "C"]


def test_walking_a_copy_is_safe() -> None:
    """walking a copy lets the original change without failing"""
    original = list("ABC")

    assert (changed_after_first(list(original), partial(original.append, "D"))
            == "no exception, saw [A, B, C]")


def test_a_fail_fast_list_counts_removals() -> None:
    """remove and pop change the size, so each one fails the walk"""
    counted = FailFastList("ABC")
    removed = FailFastList("ABC")

    assert changed_after_first(counted, partial(counted.remove, "C")) == "RuntimeError after [A]"
    assert changed_after_first(removed, partial(removed.pop, 0)) == "RuntimeError after [A]"
    assert list(counted) == ["A", "B"]
    assert list(removed) == ["B", "C"]


def test_the_run_prints_the_outcomes() -> None:
    """the robust run prints the outcomes, grouped by what the walk does"""
    assert by(walk.change_during_the_walk) == [
        "Fails:",
        "  dict, remove C: RuntimeError after [A]",
        "  FailFastList, add D: RuntimeError after [A]",
        "Ignores the change:",
        "  CopyOnWriteList, add D: no exception, saw [A, B, C]",
        "  a copy of a list, add D: no exception, saw [A, B, C]",
        "Sees the change, and never fails:",
        "  list, add D: no exception, saw [A, B, C, D]",
        "Replacing an element:",
        "  list, set C to Z: no exception, saw [A, B, Z]",
        "  dict, set C to 9: no exception, saw [A, B, C]",
    ]
