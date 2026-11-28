"""GoF's font dialog, before and after the pattern."""

from printed import by, count_of, held_by, tidy_code_of

from dev.kaldiroglu.mediator.gof import problem, solution
from dev.kaldiroglu.mediator.gof.solution import (
    Button,
    DialogDirector,
    EntryField,
    FontDialogDirector,
    ListBox,
    Widget,
)


def test_the_director_knows_its_widgets() -> None:
    """the director holds each widget by its class, and names each one in
    `widget_changed`, so a new widget is an edit to the director
    """
    director = FontDialogDirector()
    widgets = {name: type(value) for name, value in vars(director).items()
               if isinstance(value, Widget)}

    assert widgets == {"font_list": ListBox, "font_name": EntryField,
                       "ok": Button, "cancel": Button}
    cases = tidy_code_of(FontDialogDirector.widget_changed)
    for name in widgets:
        assert count_of(cases, f"case self.{name}:") == 1, name


def test_selecting_a_font() -> None:
    """with a director: selecting a font fills the field and enables OK"""
    dialog = FontDialogDirector()
    assert not dialog.ok.enabled

    dialog.font_list.select("Helvetica")

    assert dialog.font_name.text == "Helvetica"
    assert dialog.ok.enabled


def test_clearing_the_field() -> None:
    """with a director: clearing the field disables OK, and a disabled OK does nothing"""
    dialog = FontDialogDirector()
    dialog.font_list.select("Helvetica")

    dialog.font_name.type_in("")
    dialog.ok.click()

    assert not dialog.ok.enabled
    assert dialog.log == []


def test_clicking_ok() -> None:
    """with a director: typing Times and clicking OK sets the font to Times; Cancel closes
    the dialog
    """
    dialog = FontDialogDirector()
    dialog.font_name.type_in("Times")
    dialog.ok.click()
    dialog.cancel.click()

    assert dialog.log == ["font set to Times", "dialog closed"]


def test_who_knows_whom() -> None:
    """before the pattern each widget holds the next one; after it each widget holds only
    the director
    """
    before = problem.FontDialog()
    assert before.font_name in held_by(before.font_list)
    assert before.ok in held_by(before.font_name)
    assert before in held_by(before.ok)

    after = FontDialogDirector()
    for widget in (after.font_list, after.font_name, after.ok, after.cancel):
        objects = [held for held in held_by(widget) if not isinstance(held, (str, bool))]
        assert objects == [after], type(widget).__name__
    assert issubclass(FontDialogDirector, DialogDirector)
    assert DialogDirector.__abstractmethods__ == frozenset({"widget_changed"})


def test_both_designs_behave_the_same() -> None:
    """both designs give the same field, the same OK button and the same result for the
    same steps
    """
    before = problem.FontDialog()
    after = FontDialogDirector()
    before.font_list.select("Helvetica")
    after.font_list.select("Helvetica")
    assert before.font_name.text == after.font_name.text
    assert before.ok.enabled == after.ok.enabled

    before.font_name.text = ""
    after.font_name.type_in("")
    assert before.ok.enabled == after.ok.enabled

    before.font_name.text = "Times"
    before.ok.click(before.font_name.text)
    after.font_name.type_in("Times")
    after.ok.click()
    assert before.log == after.log


def test_problem_output() -> None:
    """the gof-problem run prints the three steps without a director"""
    assert by(problem.font_dialog) == [
        "After selecting: field 'Helvetica', OK enabled True",
        "After clearing:  OK enabled False",
        "After OK:        [font set to Times]",
        "ListBox holds the EntryField, and EntryField holds the Button.",
    ]


def test_solution_output() -> None:
    """the gof-solution run prints the same three steps with a director, then Cancel"""
    assert by(solution.font_dialog_director) == [
        "After selecting: field 'Helvetica', OK enabled True",
        "After clearing:  OK enabled False",
        "After OK and Cancel: [font set to Times, dialog closed]",
    ]
