"""Before the pattern: a menu item that branches on its own label."""

from collections.abc import Callable

from dev.kaldiroglu.command.gof.common import Application, Document


class MenuItem:
    """A menu item that knows what it does.

    This is the design GoF's motivation says a toolkit cannot have: "the toolkit can't
    implement the request explicitly in the button or menu, because only applications that
    use the toolkit know what should be done on which object" (p. 233). Here it does
    anyway. So the toolkit's menu item imports the application's classes, branches on its
    own label, and has to be edited for every menu entry any application will ever add.

    The label is a string, so a menu entry spelled differently from its case is accepted
    when it is made, and fails the first time somebody clicks it.
    """

    def __init__(self, label: str, application: Application,
                 ask_user: Callable[[], str]) -> None:
        self.label = label
        self._application = application   # the toolkit now knows the application
        self._ask_user = ask_user         # stands in for a file dialog

    def clicked(self) -> None:
        match self.label:
            case "Open":
                document = Document(self._ask_user(), self._application.clipboard)
                self._application.add(document)
                document.open()
            case "Copy":
                self._application.current.copy()
            case "Paste":
                self._application.current.paste()
            case _:
                raise ValueError(f"no such menu entry: {self.label}")


def click_three_labels() -> None:
    """Open, Copy and Paste through the branch on the label, then a misspelled label fails."""
    application = Application()
    MenuItem("Open", application, lambda: "letter").clicked()
    letter = application.current
    letter.type("Dear Deniz")

    MenuItem("Copy", application, lambda: "").clicked()
    MenuItem("Paste", application, lambda: "").clicked()
    print(f"Open, Copy, Paste clicked. The letter reads: {letter.text}")

    misspelled = MenuItem("paste", application, lambda: "")
    try:
        misspelled.clicked()
    except ValueError as error:
        print(f"A menu entry labeled 'paste' was created, and the first click failed: {error}")
