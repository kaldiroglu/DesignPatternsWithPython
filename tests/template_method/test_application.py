"""GoF's application framework, before and after the pattern."""

from printed import by

from dev.kaldiroglu.template_method.gof import problem, solution
from dev.kaldiroglu.template_method.gof.solution import (
    Application,
    Document,
    DrawApplication,
    SpreadsheetApplication,
)

DRAW_EVENTS = ("open house.draw", "read shapes from house.draw")
SPREADSHEET_EVENTS = ("remember budget.sheet as the last file", "open budget.sheet",
                      "read cells from budget.sheet")


def test_the_problem_run() -> None:
    """the problem run opens one file of each kind, and ignores the file the drawing program
    cannot open
    """
    assert by(problem.open_two_files) == [
        "Draw:        [open house.draw, read shapes from house.draw]",
        "Spreadsheet: [remember budget.sheet as the last file, open budget.sheet, "
        "read cells from budget.sheet]",
        "The same steps are written twice, once in each class.",
    ]


def test_the_solution_run() -> None:
    """the solution run prints the same steps, and the spreadsheet opened 1 document"""
    assert by(solution.open_two_files) == [
        "Draw:        [open house.draw, read shapes from house.draw]",
        "Spreadsheet: [remember budget.sheet as the last file, open budget.sheet, "
        "read cells from budget.sheet]",
        "Documents the spreadsheet opened: 1",
    ]


def test_the_problem_applications_produce_the_same_steps() -> None:
    """before the pattern: each application writes the whole algorithm and gets the same steps"""
    draw = problem.DrawApplication()
    draw.open_document("house.draw")
    draw.open_document("budget.sheet")
    sheet = problem.SpreadsheetApplication()
    sheet.open_document("budget.sheet")

    assert draw.events == DRAW_EVENTS
    assert sheet.events == SPREADSHEET_EVENTS


def test_the_solution_applications_produce_the_same_steps() -> None:
    """with the pattern: the same steps, in the order the template method fixes"""
    draw = DrawApplication()
    draw.open_document("house.draw")
    sheet = SpreadsheetApplication()
    sheet.open_document("budget.sheet")

    assert draw.events == DRAW_EVENTS
    assert sheet.events == SPREADSHEET_EVENTS
    assert draw.documents[0].is_open
    assert sheet.documents[0].is_open


def test_a_file_that_cannot_be_opened_is_ignored() -> None:
    """a file the application cannot open adds no document and no event"""
    draw = DrawApplication()

    draw.open_document("budget.sheet")

    assert draw.documents == ()
    assert draw.events == ()


def test_the_kinds_of_method() -> None:
    """open_document is marked final; _can_open_document and _do_create_document are abstract;
    the hook is not
    """
    assert getattr(Application.open_document, "__final__", False) is True
    assert Application.__abstractmethods__ == {"_can_open_document", "_do_create_document"}
    assert "_about_to_open_document" in vars(Application)
    assert "_about_to_open_document" not in Application.__abstractmethods__
    assert Document.__abstractmethods__ == {"do_read"}


def test_only_the_spreadsheet_uses_the_hook() -> None:
    """only the spreadsheet overrides the hook; the drawing program leaves it alone"""
    assert "_about_to_open_document" not in vars(DrawApplication)
    assert "_about_to_open_document" in vars(SpreadsheetApplication)


def test_no_document_stops_the_algorithm() -> None:
    """when the factory method creates no document, nothing is added and nothing is read"""

    class Refuses(Application):
        def _can_open_document(self, name: str) -> bool:
            return True

        def _do_create_document(self, name: str) -> Document | None:
            return None

    refuses = Refuses()
    refuses.open_document("anything")

    assert refuses.documents == ()
    assert refuses.events == ()
