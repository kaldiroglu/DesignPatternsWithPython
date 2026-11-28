"""Before the pattern: each application writes the whole of opening a document.

GoF's framework has many applications, such as a drawing program and a spreadsheet, and
opening a document is the same five steps in all of them: check the file, create the
document, add it to the list, open it, read it. Here each application has its own copy.
The two classes have the same steps, in the same order, and two of the steps differ.
"""

from dev.kaldiroglu.template_method.gof.common import listed


class DrawApplication:
    """Before the pattern, first copy: the drawing program opens `.draw` files."""

    def __init__(self) -> None:
        self._documents: list[str] = []
        self._events: list[str] = []

    def open_document(self, name: str) -> None:
        if not name.endswith(".draw"):
            return
        self._documents.append(name)
        self._events.append(f"open {name}")
        self._events.append(f"read shapes from {name}")

    @property
    def events(self) -> tuple[str, ...]:
        """What the application did, in order."""
        return tuple(self._events)


class SpreadsheetApplication:
    """Before the pattern, second copy. The spreadsheet also wants to remember the last file
    it opened, so it adds a step: in its own copy of the algorithm, in a place it chose.
    """

    def __init__(self) -> None:
        self._documents: list[str] = []
        self._events: list[str] = []

    def open_document(self, name: str) -> None:
        if not name.endswith(".sheet"):
            return
        self._documents.append(name)
        self._events.append(f"remember {name} as the last file")
        self._events.append(f"open {name}")
        self._events.append(f"read cells from {name}")

    @property
    def events(self) -> tuple[str, ...]:
        """What the application did, in order."""
        return tuple(self._events)


def open_two_files() -> None:
    """Opens one file in each application; each has its own copy of the steps."""
    draw = DrawApplication()
    draw.open_document("house.draw")
    draw.open_document("budget.sheet")  # not a drawing: nothing happens
    print(f"Draw:        {listed(draw.events)}")

    sheet = SpreadsheetApplication()
    sheet.open_document("budget.sheet")
    print(f"Spreadsheet: {listed(sheet.events)}")
    print("The same steps are written twice, once in each class.")
