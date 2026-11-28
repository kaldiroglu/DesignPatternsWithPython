"""GoF's constraint solver: A at 0, B at 100, the bend at 50; B moves 60 to the left."""

from dataclasses import FrozenInstanceError, fields

import pytest
from printed import by

from dev.kaldiroglu.memento.gof import problem, solution
from dev.kaldiroglu.memento.gof.common import Graphic
from dev.kaldiroglu.memento.gof.solution import ConstraintSolver, MoveCommand


def test_undo_by_moving_back() -> None:
    """before the pattern: the bend goes 50, 20, and stays at 20 after undo"""
    a = Graphic("A", 0)
    b = Graphic("B", 100)
    solver = problem.ConstraintSolver(a, b)
    move = problem.MoveCommand(solver, b, -60)

    assert solver.line == "A 0 -> bend 50 -> B 100"
    move.execute()
    assert solver.line == "A 0 -> bend 20 -> B 40"
    move.unexecute()
    assert solver.line == "A 0 -> bend 20 -> B 100", "B is back, the bend is not"


def test_undo_with_a_memento() -> None:
    """with a memento: the bend goes 50, 20, and is at 50 again after undo"""
    a = Graphic("A", 0)
    b = Graphic("B", 100)
    solver = ConstraintSolver(a, b)
    move = MoveCommand(solver, b, -60)

    assert solver.line == "A 0 -> bend 50 -> B 100"
    move.execute()
    assert solver.line == "A 0 -> bend 20 -> B 40"
    move.unexecute()
    assert solver.line == "A 0 -> bend 50 -> B 100"


def _after_two_moves_and_undos(reverse_order: bool) -> str:
    a = Graphic("A", 0)
    b = Graphic("B", 100)
    solver = ConstraintSolver(a, b)
    move_b = MoveCommand(solver, b, -60)
    move_a = MoveCommand(solver, a, 30)
    move_b.execute()
    move_a.execute()
    undos = (move_a, move_b) if reverse_order else (move_b, move_a)
    for move in undos:
        move.unexecute()
    return solver.line


def test_two_moves_two_undos() -> None:
    """two moves and two undos: given back in reverse order the bend is right, in another
    order it is wrong
    """
    assert _after_two_moves_and_undos(reverse_order=True) == "A 0 -> bend 50 -> B 100"
    assert _after_two_moves_and_undos(reverse_order=False) == "A 0 -> bend 20 -> B 100"


def test_the_memento_is_closed() -> None:
    """the memento's one attribute starts with an underscore, it has no public name of its
    own, and it is frozen
    """
    assert [field.name for field in fields(ConstraintSolver.Memento)] == ["_bend_x"]
    assert [name for name in vars(ConstraintSolver.Memento) if not name.startswith("_")] == []

    memento = ConstraintSolver(Graphic("A", 0), Graphic("B", 100)).create_memento()
    with pytest.raises(FrozenInstanceError):
        memento._bend_x = 0  # type: ignore[misc]


def test_problem_run() -> None:
    """before the pattern the run prints the bend at each step: after undo it is still at 20"""
    assert by(problem.undo_by_moving_back) == [
        "At the start: A 0 -> bend 50 -> B 100",
        "After move:   A 0 -> bend 20 -> B 40",
        "After undo:   A 0 -> bend 20 -> B 100",
    ]


def test_solution_run() -> None:
    """with the pattern the run prints the bend at each step: after undo it is at 50 again"""
    assert by(solution.undo_with_a_memento) == [
        "At the start: A 0 -> bend 50 -> B 100",
        "After move:   A 0 -> bend 20 -> B 40",
        "After undo:   A 0 -> bend 50 -> B 100",
    ]
