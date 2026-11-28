"""After the pattern: the application's commands, given to the toolkit's menu items.

GoF roles: `toolkit.Command` is the Command; `PasteCommand`, `OpenCommand`,
`toolkit.MacroCommand` and `toolkit.SimpleCommand` are ConcreteCommands; `toolkit.MenuItem`
is the Invoker; `common.Document` and `common.Application` are the Receivers.
"""

from collections.abc import Callable
from dataclasses import dataclass

from dev.kaldiroglu.command.gof.common import Application, Document
from dev.kaldiroglu.command.gof.toolkit import MacroCommand, Menu, MenuItem, SimpleCommand


@dataclass(frozen=True)
class PasteCommand:
    """A ConcreteCommand: GoF's PasteCommand, whose "receiver is the Document object it is
    supplied upon instantiation" (p. 234).

    It binds a receiver to an action and does nothing else. The work is the document's.
    """

    document: Document

    def execute(self) -> None:
        self.document.paste()


@dataclass(frozen=True)
class OpenCommand:
    """A ConcreteCommand that does more than forward: GoF's OpenCommand.

    It asks the user for a name, creates a document, adds it to the application and opens
    it. Several steps and a question to the user: a command can be as clever as the request
    needs. How clever it should be is GoF implementation issue 1 (how intelligent should a
    command be?): somewhere between forwarding to a receiver and doing the whole job itself.

    `ask_user` stands in for a file dialog. A dialog that is cancelled answers `None` or a
    blank name, and then nothing is opened.
    """

    application: Application
    ask_user: Callable[[], str | None]

    def execute(self) -> None:
        name = self.ask_user()
        if not name or name.isspace():
            return                    # the user cancelled the dialog
        document = Document(name, self.application.clipboard)
        self.application.add(document)
        document.open()


def sample_report() -> Document:
    """A report opened through a menu item, with "Hello" typed and copied."""
    application = Application()
    MenuItem("Open", OpenCommand(application, lambda: "report")).clicked()
    report = application.current
    report.type("Hello")
    report.copy()
    return report


def paste_command() -> None:
    """A menu item holds a PasteCommand and runs it when it is clicked."""
    report = sample_report()
    MenuItem("Paste", PasteCommand(report)).clicked()
    print(f"Paste clicked. The report reads: {report.text}")


def three_commands() -> None:
    """A command that does real work, OpenCommand, and one that combines others, a macro."""
    application = Application()
    MenuItem("Open", OpenCommand(application, lambda: "report")).clicked()
    opened = application.current
    print(f"Open clicked. Opened '{opened.name}': {str(opened.is_open).lower()}")

    report = sample_report()
    paste_twice = MacroCommand().add(PasteCommand(report)).add(PasteCommand(report))
    MenuItem("Paste twice", paste_twice).clicked()
    print(f"A macro of {len(paste_twice)} commands clicked. The report reads: {report.text}")


def simple_command() -> None:
    """A SimpleCommand made from Document.paste is "Paste again"; a wrong label is refused."""
    report = sample_report()
    menu = (Menu()
            .add(MenuItem("Paste", PasteCommand(report)))
            .add(MenuItem("Paste again", SimpleCommand(report, Document.paste))))
    menu.click("Paste")
    menu.click("Paste again")
    print(f"Menu [{', '.join(menu.labels)}] clicked. The report reads: {report.text}")

    try:
        menu.click("paste")
    except ValueError as error:
        print(f"A label the menu does not have is refused: {error}")
