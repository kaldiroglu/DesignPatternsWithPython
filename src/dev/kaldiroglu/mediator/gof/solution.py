"""GoF's design: every widget reports its changes to a director, and only to it.

`DialogDirector` and `Widget` are base classes, as in GoF's sample code. The design taught
here shares code by inheritance: every widget gets its director and `_changed` from
`Widget`, and every director must write `widget_changed`. A widget passes itself to
`widget_changed`, so the director knows which widget changed: GoF implementation issue 2
(Colleague-Mediator communication).

The widgets are general. The same `ListBox`, `EntryField` and `Button` could be used in any
other dialog with a different director.
"""

from abc import ABC, abstractmethod


class DialogDirector(ABC):
    """The Mediator: GoF's `DialogDirector`. Every widget reports its changes here."""

    @abstractmethod
    def widget_changed(self, widget: Widget) -> None: ...


class Widget:
    """The Colleague: a widget knows its director and nothing else. When something happens
    to it, it says so with `_changed()`.
    """

    def __init__(self, director: DialogDirector) -> None:
        self._director = director

    def _changed(self) -> None:
        self._director.widget_changed(self)


class ListBox(Widget):
    """A ConcreteColleague: a list. It reports a selection and knows no other widget."""

    def __init__(self, director: DialogDirector) -> None:
        super().__init__(director)
        self._selection = ""

    def select(self, item: str) -> None:
        self._selection = item
        self._changed()

    @property
    def selection(self) -> str:
        return self._selection


class EntryField(Widget):
    """A ConcreteColleague: a text field.

    The user types with `type_in`, which reports the change. The director sets `text`,
    which does not report it back.
    """

    def __init__(self, director: DialogDirector) -> None:
        super().__init__(director)
        self.text = ""

    def type_in(self, text: str) -> None:
        self.text = text
        self._changed()


class Button(Widget):
    """A ConcreteColleague: a button. A click on a disabled button does nothing."""

    def __init__(self, director: DialogDirector) -> None:
        super().__init__(director)
        self.enabled = False

    def click(self) -> None:
        if self.enabled:
            self._changed()


class FontDialogDirector(DialogDirector):
    """The ConcreteMediator: GoF's `FontDialogDirector`. It creates the widgets and holds
    the whole behavior of the dialog in one method.
    """

    def __init__(self) -> None:
        self.log: list[str] = []
        self.font_list = ListBox(self)
        self.font_name = EntryField(self)
        self.ok = Button(self)
        self.cancel = Button(self)
        self.cancel.enabled = True

    def widget_changed(self, widget: Widget) -> None:
        match widget:
            case self.font_list:
                self.font_name.text = self.font_list.selection
                self.ok.enabled = True
            case self.font_name:
                self.ok.enabled = bool(self.font_name.text)
            case self.ok:
                self.log.append(f"font set to {self.font_name.text}")
            case self.cancel:
                self.log.append("dialog closed")


def font_dialog_director() -> None:
    """With a director: every widget reports to it, and it decides what changes."""
    director = FontDialogDirector()
    director.font_list.select("Helvetica")
    print(f"After selecting: field '{director.font_name.text}', OK enabled {director.ok.enabled}")
    director.font_name.type_in("")
    print(f"After clearing:  OK enabled {director.ok.enabled}")
    director.font_name.type_in("Times")
    director.ok.click()
    director.cancel.click()
    print(f"After OK and Cancel: [{', '.join(director.log)}]")
