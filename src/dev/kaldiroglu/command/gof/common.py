"""The application's side: a clipboard, documents, and the application that holds them.

These are the Receivers. They know how to open, copy and paste, and nothing about menus.
"""

from dataclasses import dataclass


@dataclass
class Clipboard:
    """What the user last copied. One per application, shared by every document in it."""

    contents: str = ""


class Document:
    """GoF's Document: a Receiver. It knows how to open, copy and paste, and it knows nothing
    about menus.

    Design Patterns, p. 233: "Document objects... are receivers of commands like
    PasteCommand".
    """

    def __init__(self, name: str, clipboard: Clipboard) -> None:
        self.name = name
        self._clipboard = clipboard
        self._text = ""
        self._is_open = False

    def open(self) -> None:
        self._is_open = True

    @property
    def is_open(self) -> bool:
        return self._is_open

    def type(self, words: str) -> None:
        self._text += words

    def copy(self) -> None:
        self._clipboard.contents = self._text

    def paste(self) -> None:
        self._text += self._clipboard.contents

    @property
    def text(self) -> str:
        return self._text


class Application:
    """GoF's Application: the other Receiver, and the object that knows which documents are
    open.

    `solution.OpenCommand` acts on this rather than on a document, because opening a
    document means creating one and adding it here.
    """

    def __init__(self) -> None:
        self.clipboard = Clipboard()
        self._documents: list[Document] = []

    def add(self, document: Document) -> None:
        self._documents.append(document)

    @property
    def documents(self) -> list[Document]:
        return list(self._documents)

    @property
    def current(self) -> Document:
        """The document most recently opened: the one the user is looking at."""
        return self._documents[-1]


def show_receivers() -> None:
    """The receivers on their own: open, copy and paste, with no menu at all."""
    application = Application()
    letter = Document("letter", application.clipboard)
    application.add(letter)
    letter.open()
    print(f"Opened '{letter.name}': {str(letter.is_open).lower()}")

    letter.type("Dear Deniz")
    letter.copy()
    print(f"Typed and copied. Clipboard holds: {application.clipboard.contents}")

    letter.paste()
    print(f"Pasted. The letter reads: {letter.text}")
    print("The document knows how to copy and paste, and nothing about menus.")
