"""GoF's design: the move command keeps a memento of the solver, and gives it back on undo.

`ConstraintSolver` is GoF's Originator, with GoF's `create_memento` and `set_memento`.
`ConstraintSolver.Memento` is GoF's `ConstraintSolverMemento`: a frozen dataclass with one
underscore attribute, `_bend_x`, and no method of its own. `MoveCommand` is the Caretaker.
It takes a memento before it moves the box; to undo, it moves the box back, gives the
memento back and solves again, in the order GoF's `Unexecute` does.

GoF implementation issue 1 (language support) asks for two levels of protection, so that
only the originator reads the memento. Python has one convention instead: a name that
starts with an underscore is not for other code. Nothing stops other code from reading
`_bend_x`; the convention and a type checker are what keep it out.
"""

from dataclasses import dataclass

from dev.kaldiroglu.memento.gof.common import Graphic


class ConstraintSolver:
    """The Originator: keeps the line between two boxes, and can save and restore its bend."""

    @dataclass(frozen=True, slots=True, repr=False, eq=False)
    class Memento:
        """The Memento: the bend, in an underscore attribute, with nothing to call."""

        _bend_x: int

    def __init__(self, start: Graphic, end: Graphic) -> None:
        self._start = start
        self._end = end
        self._bend_x = (start.x + end.x) // 2

    def solve(self) -> None:
        low, high = sorted((self._start.x, self._end.x))
        if not low < self._bend_x < high:
            self._bend_x = (low + high) // 2

    def create_memento(self) -> ConstraintSolver.Memento:
        return ConstraintSolver.Memento(self._bend_x)

    def set_memento(self, memento: ConstraintSolver.Memento) -> None:
        self._bend_x = memento._bend_x

    @property
    def line(self) -> str:
        return (f"{self._start.name} {self._start.x} -> bend {self._bend_x} -> "
                f"{self._end.name} {self._end.x}")


class MoveCommand:
    """The Caretaker: GoF's `MoveCommand`. It asks the solver for a memento before the move,
    and gives it back on undo.
    """

    _state: ConstraintSolver.Memento

    def __init__(self, solver: ConstraintSolver, target: Graphic, dx: int) -> None:
        self._solver = solver
        self._target = target
        self._dx = dx

    def execute(self) -> None:
        self._state = self._solver.create_memento()
        self._target.move(self._dx)
        self._solver.solve()

    def unexecute(self) -> None:
        self._target.move(-self._dx)
        self._solver.set_memento(self._state)
        self._solver.solve()


def undo_with_a_memento() -> None:
    """With a memento: the command gives the solver its bend back, so the bend is at 50."""
    a = Graphic("A", 0)
    b = Graphic("B", 100)
    solver = ConstraintSolver(a, b)
    move = MoveCommand(solver, b, -60)

    print(f"At the start: {solver.line}")
    move.execute()
    print(f"After move:   {solver.line}")
    move.unexecute()
    print(f"After undo:   {solver.line}")
