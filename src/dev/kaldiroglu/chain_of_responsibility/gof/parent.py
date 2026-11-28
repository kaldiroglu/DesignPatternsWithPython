"""The help chain made from a link the widgets already have: GoF implementation issue 1
(implementing the successor chain), "use existing links".

Every widget keeps its parent, the widget that holds it. `path` uses the parent to say where
the widget is. `handle_help` uses the same parent as the next link of the help chain. No
link is added for the chain.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Widget:
    """A control on the screen: the editor, a dialog or a button."""

    parent: Widget | None
    name: str
    topic: str | None = None

    @property
    def path(self) -> str:
        """Where the widget is: the names of its parents, then its own."""
        if self.parent is None:
            return self.name
        return f"{self.parent.path} > {self.name}"

    def handle_help(self) -> str:
        """Shows this widget's help, or passes the request to its parent."""
        if self.topic is not None:
            return f"Help: {self.topic}"
        if self.parent is not None:
            return self.parent.handle_help()
        return "No help is available."


def buttons_and_paths() -> None:
    """Three buttons, each with where it is and then its help, through the parent link."""
    editor = Widget(None, "editor", "this is the editor. Press F1 on any control.")
    print_dialog = Widget(editor, "print dialog", "the print dialog lets you choose a printer.")
    print_button = Widget(print_dialog, "print button", "print the document.")
    ok = Widget(print_dialog, "OK button")
    font = Widget(Widget(editor, "font dialog"), "font button")

    for button in (print_button, ok, font):
        print(f"{button.path}: {button.handle_help()}")
