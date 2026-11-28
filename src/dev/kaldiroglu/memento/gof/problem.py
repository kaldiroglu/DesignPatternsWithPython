"""GoF's motivation, before the pattern: undo a move by moving the box back.

The solver keeps a line between two boxes, with a bend at `_bend_x`. After a move, it keeps
the bend where it is if the bend still lies between the boxes; otherwise it puts the bend
in the middle. So the line depends on the moves that came before, not only on where the
boxes are now, and moving a box back does not always give the old line back.

To put the bend back, the move command would need the solver's `_bend_x`: a property that
any caller could read and set.
"""

from dataclasses import dataclass

from dev.kaldiroglu.memento.gof.common import Graphic


class ConstraintSolver:
    """Keeps the line between two boxes."""

    def __init__(self, start: Graphic, end: Graphic) -> None:
        self._start = start
        self._end = end
        self._bend_x = (start.x + end.x) // 2

    def solve(self) -> None:
        low, high = sorted((self._start.x, self._end.x))
        if not low < self._bend_x < high:
            self._bend_x = (low + high) // 2

    @property
    def line(self) -> str:
        return (f"{self._start.name} {self._start.x} -> bend {self._bend_x} -> "
                f"{self._end.name} {self._end.x}")


@dataclass(frozen=True)
class MoveCommand:
    """Undo by doing the opposite: move the box back and solve again. The box returns to
    its place, but the bend stays where the solver put it during the move.
    """

    solver: ConstraintSolver
    target: Graphic
    dx: int

    def execute(self) -> None:
        self.target.move(self.dx)
        self.solver.solve()

    def unexecute(self) -> None:
        self.target.move(-self.dx)
        self.solver.solve()


def undo_by_moving_back() -> None:
    """Without a memento: B moves back to 100, and the bend stays at 20."""
    a = Graphic("A", 0)
    b = Graphic("B", 100)
    solver = ConstraintSolver(a, b)
    move = MoveCommand(solver, b, -60)

    print(f"At the start: {solver.line}")
    move.execute()
    print(f"After move:   {solver.line}")
    move.unexecute()
    print(f"After undo:   {solver.line}")
