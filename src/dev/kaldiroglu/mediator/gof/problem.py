"""GoF's motivation, before the pattern: a font dialog whose widgets call each other.

The list box knows the entry field, the entry field knows the OK button, and the OK button
knows the dialog. Each widget class is written for this dialog and cannot be used in
another one, and the dialog's behavior is spread over all of them.
"""


class Button:
    """The OK button. It holds the dialog, to apply the font."""

    def __init__(self, dialog: FontDialog) -> None:
        self._dialog = dialog
        self.enabled = False

    def click(self, font: str) -> None:
        if self.enabled:
            self._dialog.apply(font)


class EntryField:
    """The font name field. It holds the OK button, and enables it itself."""

    def __init__(self, ok: Button) -> None:
        self._ok = ok
        self._text = ""

    @property
    def text(self) -> str:
        return self._text

    @text.setter
    def text(self, text: str) -> None:
        self._text = text
        self._ok.enabled = bool(text)           # the entry field enables the button itself


class ListBox:
    """The list of fonts. It holds the entry field, and fills it itself."""

    def __init__(self, font_name: EntryField) -> None:
        self._font_name = font_name

    def select(self, font: str) -> None:
        self._font_name.text = font             # the list box updates the entry field itself


class FontDialog:
    """The dialog. It creates the widgets, each one with the next one it must call."""

    def __init__(self) -> None:
        self.log: list[str] = []
        self.ok = Button(self)
        self.font_name = EntryField(self.ok)
        self.font_list = ListBox(self.font_name)

    def apply(self, font: str) -> None:
        self.log.append(f"font set to {font}")


def font_dialog() -> None:
    """Without a director: the list box sets the field, and the field enables the button."""
    dialog = FontDialog()
    dialog.font_list.select("Helvetica")
    print(f"After selecting: field '{dialog.font_name.text}', OK enabled {dialog.ok.enabled}")
    dialog.font_name.text = ""
    print(f"After clearing:  OK enabled {dialog.ok.enabled}")
    dialog.font_name.text = "Times"
    dialog.ok.click(dialog.font_name.text)
    print(f"After OK:        [{', '.join(dialog.log)}]")
    print("ListBox holds the EntryField, and EntryField holds the Button.")
