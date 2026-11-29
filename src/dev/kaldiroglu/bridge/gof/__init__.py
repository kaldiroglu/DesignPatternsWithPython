"""GoF's own example: a window that must run on the X Window System and on Presentation
Manager.

`common` holds the grid of characters both designs draw on. `problem` makes the platform a
subclass of the window. `solution` is the Bridge: the window holds a `WindowImp`.
"""
