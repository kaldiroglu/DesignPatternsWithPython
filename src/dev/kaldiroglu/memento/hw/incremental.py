"""Homework 3: a memento of only what changed.

A sheet has ten thousand cells, and an edit changes two. Saving every cell before every
edit would cost a lot. So a memento holds only the old values of the cells one edit
changed: GoF implementation issue 2 (storing incremental changes). This works because the
mementos are given back in the reverse order they were made.
"""

from collections.abc import Mapping
from dataclasses import dataclass


class Sheet:
    """The Originator: a sheet of cells named like `R1C1`, each holding a number."""

    @dataclass(frozen=True, slots=True, repr=False, eq=False)
    class Change:
        """The Memento: the old values of the changed cells only. `len()` gives their number."""

        _old_values: Mapping[str, int]

        def __len__(self) -> int:
            return len(self._old_values)

    def __init__(self, rows: int, columns: int) -> None:
        self._cells = {f"R{row}C{column}": 0
                       for row in range(1, rows + 1) for column in range(1, columns + 1)}

    def update(self, new_values: Mapping[str, int]) -> Sheet.Change:
        """Sets several cells in one edit, and returns what undoes exactly that edit."""
        old_values = {cell: self._cells[cell] for cell in new_values}
        self._cells.update(new_values)
        return Sheet.Change(old_values)

    def undo(self, change: Sheet.Change) -> None:
        self._cells.update(change._old_values)

    def __getitem__(self, cell: str) -> int:
        return self._cells[cell]

    def __len__(self) -> int:
        """The number of cells in the sheet."""
        return len(self._cells)


def two_cells() -> None:
    """Edits two cells of a 100 by 100 sheet and undoes the edit."""
    sheet = Sheet(100, 100)
    change = sheet.update({"R1C1": 5, "R1C2": 7})

    print(f"Cells in the sheet: {len(sheet)}")
    print(f"Cells in the memento: {len(change)}")
    print(f"After the edit: R1C1 = {sheet['R1C1']}, R1C2 = {sheet['R1C2']}")

    sheet.undo(change)
    print(f"After undo:     R1C1 = {sheet['R1C1']}, R1C2 = {sheet['R1C2']}")
