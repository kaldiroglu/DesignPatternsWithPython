"""The toolkit's side of the pattern: commands, menu items and menus.

Nothing here imports from the application. This module could ship in a library written
years before the application that uses it, which is GoF's point about menus.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Protocol, Self, runtime_checkable


@runtime_checkable
class Command(Protocol):
    """The Command: "declares an interface for executing an operation" (p. 233).

    One method, with no arguments. A menu item that holds one can ask for it to happen
    without knowing what "it" is or what it happens to.
    """

    def execute(self) -> None: ...


@dataclass
class MenuItem:
    """The Invoker: GoF's MenuItem, which "asks the command to carry out the request".

    Compare `problem.MenuItem`. That one imported the application and branched on its own
    label. This one knows a label and a command and nothing else. The command is a public
    field, so the same item can be given a different job while the program runs:
    `item.command = PasteCommand(report)`.
    """

    label: str
    command: Command

    def clicked(self) -> None:
        self.command.execute()


class Menu:
    """A list of menu items. It knows labels and commands, and nothing else."""

    def __init__(self) -> None:
        self._items: list[MenuItem] = []

    def add(self, item: MenuItem) -> Self:
        self._items.append(item)
        return self

    def click(self, label: str) -> None:
        item = next((item for item in self._items if item.label == label), None)
        if item is None:
            raise ValueError(f"no item labeled {label}")
        item.clicked()

    @property
    def labels(self) -> list[str]:
        return [item.label for item in self._items]


class MacroCommand:
    """A ConcreteCommand made of commands: GoF's MacroCommand.

    "A MacroCommand has no explicit receiver, because the commands it sequences define their
    own receiver" (p. 235). It is a Composite of commands, and a menu item that holds one
    cannot tell it from any other command. `len(macro)` is how many commands it holds.
    """

    def __init__(self) -> None:
        self._commands: list[Command] = []

    def add(self, command: Command) -> Self:
        self._commands.append(command)
        return self

    def remove(self, command: Command) -> None:
        self._commands.remove(command)

    def __len__(self) -> int:
        return len(self._commands)

    def execute(self) -> None:
        for command in self._commands:
            command.execute()


@dataclass(frozen=True)
class SimpleCommand[R]:
    """GoF's SimpleCommand: one class for every command that only forwards.

    In the book it is a template class that holds a receiver and one of the receiver's
    member functions, so that a paste needs no PasteCommand class of its own. That is GoF
    implementation issue 4 (using C++ templates). Here the member function is a plain function
    of the receiver, and the whole of `PasteCommand` becomes
    `SimpleCommand(document, Document.paste)`.

    The limit is the same as in the book: it suits commands that cannot be undone and take
    no arguments. Anything that has to remember what it did needs a class.
    """

    receiver: R
    action: Callable[[R], object] = field(repr=False)

    def execute(self) -> None:
        self.action(self.receiver)
