"""GoF's context-sensitive help, before and after the pattern."""

from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.chain_of_responsibility.gof import problem
from dev.kaldiroglu.chain_of_responsibility.gof import solution as gof_solution
from dev.kaldiroglu.chain_of_responsibility.gof.problem import help_for
from dev.kaldiroglu.chain_of_responsibility.gof.solution import (
    Application,
    Button,
    Dialog,
    HelpHandler,
    Widget,
)

EDITOR = "this is the editor. Press F1 on any control."
PRINT_DIALOG = "the print dialog lets you choose a printer."


def test_a_button_with_help() -> None:
    """the print button answers itself"""
    editor = Application(EDITOR)
    print_button = Button(Dialog(editor, PRINT_DIALOG), "print the document.")

    assert print_button.handle_help() == "Help: print the document."


def test_the_ok_button_gets_the_dialogs_help() -> None:
    """the OK button has no help, so its dialog answers and the application is never asked"""
    editor = Application(EDITOR)
    ok = Button(Dialog(editor, PRINT_DIALOG))

    assert not ok.has_help
    assert ok.handle_help() == f"Help: {PRINT_DIALOG}"


def test_the_application_answers_last() -> None:
    """a button on a dialog with no help gets the application's help"""
    editor = Application(EDITOR)
    font = Button(Dialog(editor))

    assert font.handle_help() == f"Help: {EDITOR}"


def test_nobody_has_help() -> None:
    """a chain where nobody has help still gives an answer"""
    lonely = Button(Dialog(Application()))

    assert lonely.handle_help() == "No help is available."


def test_the_help_function_knows_every_control() -> None:
    """before the pattern, one function knows every control by name"""
    assert help_for("print button") == "Help: print the document."
    assert help_for("ok button") == f"Help: {PRINT_DIALOG}"
    assert help_for("font button") == f"Help: {EDITOR}"
    code = tidy_code_of(help_for)
    assert count_of(code, 'case "') + count_of(code, '|"') == 4, (
        "print button, ok button, printer list and print dialog")


def test_problem_output() -> None:
    """the gof problem run asks the help function about four controls"""
    assert by(problem.help_desk) == [
        "print button: Help: print the document.",
        f"ok button: Help: {PRINT_DIALOG}",
        f"printer list: Help: {PRINT_DIALOG}",
        f"font button: Help: {EDITOR}",
        "A new button is one more case in help_for.",
    ]


def test_solution_output() -> None:
    """the gof solution run asks four controls in the chain; the first three get the help
    function's answers
    """
    lines = by(gof_solution.help_chain)

    assert lines == [
        "print button (has help):        Help: print the document.",
        f"ok button (asks its dialog):    Help: {PRINT_DIALOG}",
        f"font button (asks the editor):  Help: {EDITOR}",
        "no help anywhere in the chain:  No help is available.",
    ]
    for line, control in zip(lines, ("print button", "ok button", "font button")):
        assert line.endswith(help_for(control)), control


def test_the_application_is_not_a_widget() -> None:
    """the application is not a widget, so the chain needs a successor link in HelpHandler"""
    assert not issubclass(Application, Widget)
    assert issubclass(Application, HelpHandler)
    button = Button(Dialog(Application(EDITOR)))
    links = [name for name, value in vars(button).items() if isinstance(value, HelpHandler)]
    assert links == ["_successor"]
    assert "__init__" not in vars(Widget), "the link is set in HelpHandler, not in Widget"
