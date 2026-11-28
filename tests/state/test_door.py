"""The door: no pattern, the states decide the next state, or a manager decides it from the
state and the request.
"""

from dataclasses import fields
from typing import get_protocol_members

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.state.door import pattern1, pattern2, problem
from dev.kaldiroglu.state.door.pattern2 import DoorStateManager, Request

STORY = [
    "Initial: False",
    "Door is already closed.",
    "After close(): False",
    "After open(): True",
    "Door is already open.",
    "After open(): True",
    "After close(): False",
    "After open(): True",
    "After close(): False",
    "Door is already closed.",
    "After close(): False",
]


def test_all_versions_behave_the_same() -> None:
    """the three versions print the same story, starting from a closed door"""
    assert by(problem.open_and_close) == STORY
    assert by(pattern1.open_and_close) == STORY
    assert by(pattern2.open_and_close) == STORY


def test_the_states_decide() -> None:
    """in pattern1 the closed state knows the open state and changes the door itself"""
    door = pattern1.Door()
    assert not door.is_open
    door.open()
    assert door.is_open
    assert by(door.open) == ["Door is already open."]
    door.close()
    assert not door.is_open

    closed_state = door._closed_state
    assert closed_state.open_state is door._open_state, "a pattern1 state holds the other states"
    assert closed_state.door is door


def test_pattern1_states_are_clean() -> None:
    """pattern1: the state protocol has only the requests, and no state stores a boolean"""
    assert get_protocol_members(pattern1.DoorState) == {"close", "is_open", "open"}

    door = pattern1.Door()
    by(lambda: (door.close(), door.open(), door.open(), door.close()))
    for state in (door._open_state, door._closed_state):
        assert not any(isinstance(value, bool) for value in vars(state).values()), (
            type(state).__name__)


def test_two_state_objects_per_door() -> None:
    """pattern1 makes two state objects for every door"""
    door = pattern1.Door()
    states = [name for name, value in vars(door).items()
              if isinstance(value, pattern1.WiredState) and name != "_state"]

    assert len(states) == 2
    assert pattern1.Door()._open_state is not door._open_state


def test_the_manager_decides() -> None:
    """pattern2: the manager decides the next state from the state and the request"""
    manager = DoorStateManager()
    closed = manager.initial
    open_ = manager.next(closed, Request.OPEN)

    assert open_.is_open
    assert manager.next(open_, Request.CLOSE) is closed
    assert manager.next(closed, Request.CLOSE) is closed, "a request with no line keeps the state"
    assert manager.next(open_, Request.OPEN) is open_


def test_pattern2_states_hold_nothing() -> None:
    """pattern2: the states hold nothing, so they know no other state and cannot change the door"""
    for state in (pattern2.OpenDoor(), pattern2.ClosedDoor()):
        assert vars(state) == {}, type(state).__name__
    assert get_protocol_members(pattern2.DoorState) == {"close", "is_open", "open"}


def test_the_door_asks_the_manager() -> None:
    """pattern2: the door asks the manager after each request"""
    door = pattern2.Door()
    assert not door.is_open
    assert by(door.close) == ["Door is already closed."]
    assert not door.is_open
    door.open()
    assert door.is_open
    assert by(door.open) == ["Door is already open."]
    door.close()
    assert not door.is_open


def test_the_problem_version() -> None:
    """the version without the pattern: one boolean, two states, one if in each method"""
    assert count_of(tidy_code_of(problem.Door), "if ") == 2, "open and close each have one if"
    assert [f.name for f in fields(problem.Door) if f.type is bool] == ["is_open"]

    door = problem.Door(is_open=False)
    assert by(door.close) == ["Door is already closed."]
    door.open()
    assert door.is_open
    assert by(door.open) == ["Door is already open."]
