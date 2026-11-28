"""GoF's own Chain of Responsibility example: context-sensitive help (Design Patterns,
pp. 223-232).

The user presses F1 on a control. If the control has its own help, it shows it; if not, its
container answers, and in the end the application does.

`problem` is one function that knows every control by name. `solution` is GoF's design: a
`HelpHandler` with a successor link of its own, as in GoF's sample code. `parent` is the
other choice of GoF implementation issue 1 (implementing the successor chain), "use existing
links": the widget's parent is the next link.
"""
