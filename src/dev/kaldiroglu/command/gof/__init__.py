"""GoF's own example (Design Patterns, pp. 233-242): menus whose items carry out requests.

`common` holds the application's side, the Receivers. `problem` is the menu item that knows
what it does. `toolkit` is the menu side of the pattern, which imports nothing from the
application, and `solution` holds the application's commands and the runs.
"""
