"""GoF's menu example, before and after the pattern. Every claim the slides make about the
menu is checked here.
"""

import ast
import inspect
from dataclasses import dataclass
from typing import get_protocol_members, get_type_hints

import pytest
from printed import SRC, by, code_of

from dev.kaldiroglu.command.gof import common, problem, solution
from dev.kaldiroglu.command.gof.common import Application, Document
from dev.kaldiroglu.command.gof.solution import OpenCommand, PasteCommand
from dev.kaldiroglu.command.gof.toolkit import (
    Command,
    MacroCommand,
    Menu,
    MenuItem,
    SimpleCommand,
)

GOF = "dev/kaldiroglu/command/gof/"
APPLICATION_MODULE = "dev.kaldiroglu.command.gof.common"


def imports_of(path: str) -> set[str]:
    """Every `module.name` a source file imports, read from its syntax tree, not its text."""
    tree = ast.parse((SRC / path).read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            names |= {f"{node.module}.{alias.name}" for alias in node.names}
        elif isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
    return names


@dataclass
class Note:
    """A command for these tests: it writes `entry` in `log` when it runs."""

    log: list[str]
    entry: str

    def execute(self) -> None:
        self.log.append(self.entry)


# --------------------------------------------------------------------- without the pattern

def test_the_problem_menu_item_imports_the_application() -> None:
    """before the pattern: the toolkit's menu item imports the application's classes"""
    imports = imports_of(GOF + "problem.py")

    assert f"{APPLICATION_MODULE}.Application" in imports
    assert f"{APPLICATION_MODULE}.Document" in imports


def test_the_problem_menu_item_works_for_its_three_labels() -> None:
    """before the pattern: the menu item branches on its label for Open, Copy and Paste"""
    application = Application()
    problem.MenuItem("Open", application, lambda: "letter").clicked()
    letter = application.current
    letter.type("Dear Deniz")

    problem.MenuItem("Copy", application, lambda: "").clicked()
    problem.MenuItem("Paste", application, lambda: "").clicked()

    assert letter.name == "letter"
    assert letter.is_open
    assert letter.text == "Dear DenizDear Deniz"


def test_a_misspelled_label_fails_on_the_first_click() -> None:
    """before the pattern: a menu entry spelled paste is accepted, and fails on the first click"""
    application = Application()
    application.add(Document("letter", application.clipboard))
    paste = problem.MenuItem("paste", application, lambda: "")

    with pytest.raises(ValueError, match="no such menu entry: paste"):
        paste.clicked()


# ------------------------------------------------------------------------ with the pattern

def test_the_toolkit_imports_nothing_from_the_application() -> None:
    """with the pattern: the module with the menu item imports nothing from the application"""
    imports = imports_of(GOF + "toolkit.py")

    assert not {name for name in imports if name.startswith(APPLICATION_MODULE)}, imports
    for receiver in ["Application", "Document", "Clipboard"]:
        for toolkit_class in [MenuItem, Menu, Command]:
            assert receiver not in code_of(toolkit_class), \
                f"{toolkit_class.__name__} must not name a receiver"


def test_the_solution_menu_item_has_no_match() -> None:
    """with the pattern: the menu item has no match on its label"""
    code = code_of(MenuItem)

    assert "match " not in code
    assert '"Paste"' not in code


def test_command_has_one_method_with_no_arguments() -> None:
    """the command protocol has one member, execute, with no arguments"""
    assert get_protocol_members(Command) == {"execute"}
    assert list(inspect.signature(Command.execute).parameters) == ["self"]


def test_paste_forwards_to_its_document() -> None:
    """a paste command forwards to the document it was given"""
    application = Application()
    letter = Document("letter", application.clipboard)
    letter.type("Hello")
    letter.copy()
    paste = MenuItem("Paste", PasteCommand(letter))

    paste.clicked()

    assert letter.text == "HelloHello"


def test_open_creates_adds_and_opens() -> None:
    """an open command asks for a name, creates a document, adds it and opens it"""
    application = Application()
    open_item = MenuItem("Open", OpenCommand(application, lambda: "report"))

    open_item.clicked()

    assert len(application.documents) == 1
    report = application.current
    assert report.name == "report"
    assert report.is_open


def test_open_does_nothing_when_cancelled() -> None:
    """an open command does nothing when the user cancels the dialog"""
    application = Application()

    OpenCommand(application, lambda: None).execute()
    OpenCommand(application, lambda: "  ").execute()

    assert application.documents == []


def test_a_macro_runs_its_commands_in_order() -> None:
    """a macro command runs its commands in order, and a menu item cannot tell it apart"""
    ran: list[str] = []
    macro = (MacroCommand()
             .add(Note(ran, "first"))
             .add(Note(ran, "second"))
             .add(Note(ran, "third")))
    item = MenuItem("Do all", macro)

    item.clicked()

    assert ran == ["first", "second", "third"]
    assert len(macro) == 3
    assert isinstance(macro, Command)


def test_a_removed_command_is_not_run() -> None:
    """a removed command is no longer run by the macro"""
    ran: list[str] = []
    second = Note(ran, "second")
    macro = MacroCommand().add(Note(ran, "first")).add(second)

    macro.remove(second)
    macro.execute()

    assert ran == ["first"]


def test_simple_command_is_paste_without_a_class() -> None:
    """SimpleCommand with Document.paste does what PasteCommand does"""
    application = Application()
    by_class = Document("a", application.clipboard)
    by_function = Document("b", application.clipboard)
    application.clipboard.contents = "text"

    PasteCommand(by_class).execute()
    SimpleCommand(by_function, Document.paste).execute()

    assert by_class.text == "text"
    assert by_function.text == by_class.text


def test_the_command_is_a_field() -> None:
    """the same menu item can be given a different job while the program runs"""
    ran: list[str] = []
    item = MenuItem("Action", Note(ran, "old job"))

    item.clicked()
    item.command = Note(ran, "new job")
    item.clicked()

    assert ran == ["old job", "new job"]
    # The hint is Command, not Command | None, so a type checker refuses None.
    assert get_type_hints(MenuItem)["command"] is Command


def test_a_menu_finds_its_item_by_label() -> None:
    """a menu clicks the item with that label, and refuses a label it does not have"""
    ran: list[str] = []
    menu = (Menu()
            .add(MenuItem("Open", Note(ran, "open")))
            .add(MenuItem("Paste", Note(ran, "paste"))))

    menu.click("Paste")

    assert ran == ["paste"]
    assert menu.labels == ["Open", "Paste"]
    with pytest.raises(ValueError, match="no item labeled paste"):
        menu.click("paste")


# ------------------------------------------------------------------- the runs the slides show

def test_paste_command_run_prints() -> None:
    """the paste-command run: the menu item pastes through its command"""
    assert by(solution.paste_command) == ["Paste clicked. The report reads: HelloHello"]


def test_three_commands_run_prints() -> None:
    """the three-commands run: an open command and a macro of two pastes"""
    assert by(solution.three_commands) == [
        "Open clicked. Opened 'report': true",
        "A macro of 2 commands clicked. The report reads: HelloHelloHello",
    ]


def test_simple_command_run_prints() -> None:
    """the simple-command run: a plain function pastes, and a wrong label is refused"""
    assert by(solution.simple_command) == [
        "Menu [Paste, Paste again] clicked. The report reads: HelloHelloHello",
        "A label the menu does not have is refused: no item labeled paste",
    ]


def test_receivers_run_prints() -> None:
    """the gof run: the receivers open, copy and paste with no menu"""
    assert by(common.show_receivers) == [
        "Opened 'letter': true",
        "Typed and copied. Clipboard holds: Dear Deniz",
        "Pasted. The letter reads: Dear DenizDear Deniz",
        "The document knows how to copy and paste, and nothing about menus.",
    ]


def test_problem_run_prints() -> None:
    """the gof-problem run: three labels work, and a misspelled one fails on its first click"""
    assert by(problem.click_three_labels) == [
        "Open, Copy, Paste clicked. The letter reads: Dear DenizDear Deniz",
        "A menu entry labeled 'paste' was created, and the first click failed:"
        " no such menu entry: paste",
    ]
