"""The help chain made from the parent link the widgets already have."""

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.chain_of_responsibility.gof import parent
from dev.kaldiroglu.chain_of_responsibility.gof.parent import Widget
from dev.kaldiroglu.chain_of_responsibility.gof.solution import Application, Button, Dialog

EDITOR = "this is the editor. Press F1 on any control."
PRINT_DIALOG = "the print dialog lets you choose a printer."


def test_same_answers_as_the_successor_link() -> None:
    """the three buttons get the same help as with a successor link"""
    editor = Widget(None, "editor", EDITOR)
    print_dialog = Widget(editor, "print dialog", PRINT_DIALOG)
    through_parent = [
        Widget(print_dialog, "print button", "print the document.").handle_help(),
        Widget(print_dialog, "OK button").handle_help(),
        Widget(Widget(editor, "font dialog"), "font button").handle_help(),
    ]

    application = Application(EDITOR)
    dialog = Dialog(application, PRINT_DIALOG)
    through_successor = [
        Button(dialog, "print the document.").handle_help(),
        Button(dialog).handle_help(),
        Button(Dialog(application)).handle_help(),
    ]

    assert through_parent == through_successor


def test_one_link_field() -> None:
    """the only field that holds another widget is parent"""
    button = Widget(Widget(None, "editor", EDITOR), "font button")

    links = [name for name, value in vars(button).items() if isinstance(value, Widget)]
    assert links == ["parent"]


def test_two_methods_use_the_parent() -> None:
    """path and handle_help both follow parent"""
    code = tidy_code_of(Widget)

    assert count_of(code, "self.parent.path") == 1, "path puts the parent's path first"
    assert count_of(code, "return self.parent.handle_help()") == 1


def test_parent_output() -> None:
    """the gof parent run prints where each button is, then its help"""
    assert by(parent.buttons_and_paths) == [
        "editor > print dialog > print button: Help: print the document.",
        f"editor > print dialog > OK button: Help: {PRINT_DIALOG}",
        f"editor > font dialog > font button: Help: {EDITOR}",
    ]
