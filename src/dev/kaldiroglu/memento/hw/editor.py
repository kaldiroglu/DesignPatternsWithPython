"""Homework 1: undo and redo in a text editor, with two stacks of mementos.

Before every change, `History` saves the current snapshot on the undo stack, and a new
change clears the redo stack. Undo saves the current snapshot on the redo stack and
restores the last one from the undo stack; redo does the opposite. A snapshot holds the
text and the cursor, so undo puts the cursor back too.
"""

from dataclasses import dataclass


class TextEditor:
    """The Originator: a text and a cursor. It saves both in a snapshot and takes them back."""

    @dataclass(frozen=True, slots=True, repr=False, eq=False)
    class Snapshot:
        """The Memento: underscore attributes only, so only the editor reads it."""

        _text: str
        _cursor: int

    def __init__(self) -> None:
        self._text = ""
        self._cursor = 0

    def type_in(self, words: str) -> None:
        self._text = self._text[:self._cursor] + words + self._text[self._cursor:]
        self._cursor += len(words)

    def move_cursor(self, position: int) -> None:
        self._cursor = max(0, min(position, len(self._text)))

    def save(self) -> TextEditor.Snapshot:
        return TextEditor.Snapshot(self._text, self._cursor)

    def restore(self, snapshot: TextEditor.Snapshot) -> None:
        self._text = snapshot._text
        self._cursor = snapshot._cursor

    def __str__(self) -> str:
        """The text, with a bar where the cursor is."""
        return f"{self._text[:self._cursor]}|{self._text[self._cursor:]}"


class History:
    """The Caretaker: undo and redo with two stacks of snapshots."""

    def __init__(self, editor: TextEditor) -> None:
        self._editor = editor
        self._undo: list[TextEditor.Snapshot] = []
        self._redo: list[TextEditor.Snapshot] = []

    def type_in(self, words: str) -> None:
        self._undo.append(self._editor.save())
        self._redo.clear()
        self._editor.type_in(words)

    def undo(self) -> None:
        if self._undo:
            self._redo.append(self._editor.save())
            self._editor.restore(self._undo.pop())

    def redo(self) -> None:
        if self._redo:
            self._undo.append(self._editor.save())
            self._editor.restore(self._redo.pop())


def two_words() -> None:
    """Types two words, undoes twice and redoes once; the bar shows the cursor."""
    editor = TextEditor()
    history = History(editor)

    history.type_in("Hello")
    history.type_in(" world")
    print(f"After typing:     {editor}")
    history.undo()
    print(f"After one undo:   {editor}")
    history.undo()
    print(f"After two undos:  {editor}")
    history.redo()
    print(f"After one redo:   {editor}")
