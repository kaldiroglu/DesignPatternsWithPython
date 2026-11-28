"""GoF's motivation, before the pattern: one function knows the help for every control.

The function must know every control by name, and which dialog each one sits in, so it can
fall back to the dialog's help and then to the application's. A new control, or a button
moved to another dialog, is an edit to this function.
"""


def help_for(control: str) -> str:
    """The help for a control, found by its name. An unknown control gets the editor's help."""
    match control:
        case "print button":
            return "Help: print the document."
        case "ok button" | "printer list":
            return "Help: the print dialog lets you choose a printer."
        case "print dialog":
            return "Help: the print dialog lets you choose a printer."
        case _:
            return "Help: this is the editor. Press F1 on any control."


def help_desk() -> None:
    """Asks for help on four controls; one match knows every control by name."""
    for control in ("print button", "ok button", "printer list", "font button"):
        print(f"{control}: {help_for(control)}")
    print("A new button is one more case in help_for.")
