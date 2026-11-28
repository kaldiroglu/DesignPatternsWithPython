"""GoF's own Memento example: a constraint solver (Design Patterns, pp. 283-291).

In a graphics editor, a line connects two boxes, and a constraint solver keeps the line
attached when a box moves. Here the line has one bend. The solver keeps the bend where it
is when it can, and moves it to the middle when a box passes it, so the line depends on the
moves that came before. `common` holds the box. `problem` undoes a move by moving the box
back. `solution` is GoF's design: the move command keeps a memento of the solver.
"""
