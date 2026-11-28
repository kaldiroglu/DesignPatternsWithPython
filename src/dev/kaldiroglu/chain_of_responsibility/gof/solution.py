"""GoF's design: every control is a `HelpHandler`, with a help topic or not, and a successor.

If it has a topic, it shows the help; if not, it passes the request to its successor. The
successor is a link of its own, as in GoF's sample code: GoF implementation issue 1
(implementing the successor chain), "define new links". The application is not a widget, so
a widget's parent could not lead to it; the link must be in `HelpHandler`. Module `parent`
shows the other choice, "use existing links".
"""


class HelpHandler:
    """The Handler: GoF's `HelpHandler`. It has a help topic or not, and a successor."""

    def __init__(self, successor: HelpHandler | None, topic: str | None) -> None:
        self._successor = successor
        self._topic = topic

    @property
    def has_help(self) -> bool:
        return self._topic is not None

    def handle_help(self) -> str:
        """Shows this handler's help, or passes the request to the successor."""
        if self.has_help:
            return f"Help: {self._topic}"
        if self._successor is not None:
            return self._successor.handle_help()
        return "No help is available."


class Widget(HelpHandler):
    """A control on the screen. Its successor is usually the widget that holds it, but any
    `HelpHandler` can be the next link.
    """


class Button(Widget):
    """A ConcreteHandler: a button, with or without its own help topic."""

    def __init__(self, parent: Widget, topic: str | None = None) -> None:
        super().__init__(parent, topic)


class Dialog(Widget):
    """A ConcreteHandler: a dialog. A dialog is not inside another widget, so GoF give it the
    application as its successor.
    """

    def __init__(self, application: Application, topic: str | None = None) -> None:
        super().__init__(application, topic)


class Application(HelpHandler):
    """A ConcreteHandler at the end of every chain: the application's general help."""

    def __init__(self, topic: str | None = None) -> None:
        super().__init__(None, topic)


def help_chain() -> None:
    """The editor's controls as a chain: a control without help asks its successor."""
    editor = Application("this is the editor. Press F1 on any control.")
    print_dialog = Dialog(editor, "the print dialog lets you choose a printer.")
    print_button = Button(print_dialog, "print the document.")
    ok = Button(print_dialog)
    font = Button(Dialog(editor))
    lonely = Button(Dialog(Application()))

    print(f"print button (has help):        {print_button.handle_help()}")
    print(f"ok button (asks its dialog):    {ok.handle_help()}")
    print(f"font button (asks the editor):  {font.handle_help()}")
    print(f"no help anywhere in the chain:  {lonely.handle_help()}")
