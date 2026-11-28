"""After the pattern: GoF's `Application` and `Document`.

`Application.open_document` is the template method. It fixes the order of the steps and
calls three kinds of operation:

- a primitive operation that a subclass must write: `_can_open_document`;
- a factory method that a subclass must write: `_do_create_document`;
- a hook that a subclass may write: `_about_to_open_document`, which does nothing here.

`Document.do_read` is a primitive operation too: each kind of document reads in its own
way. GoF implementation issue 3 (naming conventions) prefixes such operations with "Do",
as in `DoCreateDocument` and `DoRead`, so a reader can see which methods a subclass writes.
"""

from abc import ABC, abstractmethod
from typing import final

from dev.kaldiroglu.template_method.gof.common import listed


class Document(ABC):
    """GoF's `Document`. Opening is the same for every kind of document; reading is not.

    `do_read` has no leading underscore because `Application`, another class, calls it.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self.is_open = False

    def open(self) -> None:
        self.is_open = True

    @abstractmethod
    def do_read(self) -> str:
        """A primitive operation: read the file in this document's own way, and say what was
        read.
        """


class DrawDocument(Document):
    """A ConcreteClass for documents: a drawing reads shapes."""

    def do_read(self) -> str:
        return f"read shapes from {self.name}"


class SpreadsheetDocument(Document):
    """A ConcreteClass for documents: a spreadsheet reads cells."""

    def do_read(self) -> str:
        return f"read cells from {self.name}"


class Application(ABC):
    """The AbstractClass: GoF's `Application`.

    `open_document` is marked `@final`, so an application changes a step but not the order
    of the steps. A type checker reports a subclass that overrides it; Python does not check
    this when the program runs. The leading underscore on the other operations says that
    they are for subclasses to write and for the template method to call.
    """

    def __init__(self) -> None:
        self._documents: list[Document] = []
        self._events: list[str] = []

    @final
    def open_document(self, name: str) -> None:
        """The template method."""
        if not self._can_open_document(name):
            return
        document = self._do_create_document(name)
        if document is None:
            return
        self._documents.append(document)
        self._about_to_open_document(document)
        document.open()
        self._events.append(f"open {name}")
        self._events.append(document.do_read())

    @abstractmethod
    def _can_open_document(self, name: str) -> bool:
        """A primitive operation: can this application open this file?"""

    @abstractmethod
    def _do_create_document(self, name: str) -> Document | None:
        """A factory method: which kind of document this application creates, if any."""

    def _about_to_open_document(self, document: Document) -> None:
        """A hook: called just before a document is opened. It does nothing by default."""

    def _record(self, event: str) -> None:
        self._events.append(event)

    @property
    def documents(self) -> tuple[Document, ...]:
        """The documents this application has opened."""
        return tuple(self._documents)

    @property
    def events(self) -> tuple[str, ...]:
        """What the application did, in order."""
        return tuple(self._events)


class DrawApplication(Application):
    """A ConcreteClass: writes the two steps it must, and leaves the hook alone."""

    def _can_open_document(self, name: str) -> bool:
        return name.endswith(".draw")

    def _do_create_document(self, name: str) -> Document:
        return DrawDocument(name)


class SpreadsheetApplication(Application):
    """A ConcreteClass that also uses the hook.

    Compare `problem.SpreadsheetApplication`, which added the same step in its own copy of
    the algorithm. Here the step goes where the template method allows it, and nowhere
    else.
    """

    def _can_open_document(self, name: str) -> bool:
        return name.endswith(".sheet")

    def _do_create_document(self, name: str) -> Document:
        return SpreadsheetDocument(name)

    def _about_to_open_document(self, document: Document) -> None:
        self._record(f"remember {document.name} as the last file")


def open_two_files() -> None:
    """Opens one file in each application; the order of the steps is in `open_document`."""
    draw = DrawApplication()
    draw.open_document("house.draw")
    draw.open_document("budget.sheet")  # not a drawing: nothing happens
    print(f"Draw:        {listed(draw.events)}")

    sheet = SpreadsheetApplication()
    sheet.open_document("budget.sheet")
    print(f"Spreadsheet: {listed(sheet.events)}")
    print(f"Documents the spreadsheet opened: {len(sheet.documents)}")
