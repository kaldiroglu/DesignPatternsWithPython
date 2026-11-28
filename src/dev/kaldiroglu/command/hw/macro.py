"""Homework: edits recorded in one editor and replayed in another."""

from dataclasses import dataclass, replace
from typing import Protocol, Self, runtime_checkable


class Editor:
    """The Receiver: a line of text with the cursor at its end."""

    def __init__(self) -> None:
        self._text = ""

    def type(self, words: str) -> None:
        self._text += words

    def delete_last(self, count: int) -> None:
        self._text = self._text[:max(0, len(self._text) - count)]

    def upper_case_last_word(self) -> None:
        start = self._text.rfind(" ") + 1
        self._text = self._text[:start] + self._text[start:].upper()

    @property
    def text(self) -> str:
        return self._text


@runtime_checkable
class EditorCommand(Protocol):
    """The Command. Besides doing its job, it can make a copy of itself aimed at another
    editor.

    Replaying a recorded macro somewhere else needs that, because a recorded command is
    bound to the editor it was recorded in. A copy that only changes its receiver is the
    Prototype pattern, the relation GoF draw between the two. Each command below is a frozen
    dataclass, so `on` is `dataclasses.replace(self, editor=other)`.
    """

    def execute(self) -> None: ...

    def on(self, other: Editor) -> Self: ...


@dataclass(frozen=True)
class TypeText:
    editor: Editor
    words: str

    def execute(self) -> None:
        self.editor.type(self.words)

    def on(self, other: Editor) -> Self:
        return replace(self, editor=other)


@dataclass(frozen=True)
class UpperCaseLastWord:
    editor: Editor

    def execute(self) -> None:
        self.editor.upper_case_last_word()

    def on(self, other: Editor) -> Self:
        return replace(self, editor=other)


@dataclass(frozen=True)
class DeleteLast:
    editor: Editor
    count: int

    def execute(self) -> None:
        self.editor.delete_last(self.count)

    def on(self, other: Editor) -> Self:
        return replace(self, editor=other)


class MacroRecorder:
    """The Invoker, with a record button.

    While recording, every command the user runs is kept as well as executed. Replaying on
    another editor runs a copy of each command aimed at that editor. The recorded commands
    are never run again, so the editor the macro was recorded in is not touched.
    `len(recorder)` is how many commands it recorded.
    """

    def __init__(self) -> None:
        self._recorded: list[EditorCommand] = []
        self._recording = False

    def start(self) -> None:
        self._recorded.clear()
        self._recording = True

    def stop(self) -> None:
        self._recording = False

    def run(self, command: EditorCommand) -> None:
        command.execute()
        if self._recording:
            self._recorded.append(command)

    def __len__(self) -> int:
        return len(self._recorded)

    def replay_on(self, other: Editor) -> None:
        for command in self._recorded:
            command.on(other).execute()


def record_and_replay() -> None:
    """Edits recorded in one editor and replayed in another, through a copy of each command."""
    first = Editor()
    recorder = MacroRecorder()

    recorder.start()
    recorder.run(TypeText(first, "hello world"))
    recorder.run(UpperCaseLastWord(first))
    recorder.run(TypeText(first, "!!"))
    recorder.run(DeleteLast(first, 1))
    recorder.stop()
    print(f"Recorded {len(recorder)} edits. First editor: {first.text}")

    second = Editor()
    second.type("goodbye ")
    recorder.replay_on(second)
    print(f"Replayed on the second editor: {second.text}")
    print(f"The first editor did not change: {first.text}")
