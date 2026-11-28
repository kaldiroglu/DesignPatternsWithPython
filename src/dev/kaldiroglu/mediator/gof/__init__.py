"""GoF's own Mediator example: a font dialog (Design Patterns, pp. 273-282).

A font dialog has a list of fonts, a text field and an OK button. Selecting a font puts its
name in the field; OK is enabled only while the field has text. `problem` is the dialog
whose widgets call each other. `solution` is GoF's design: a `FontDialogDirector` that the
widgets report to.
"""
