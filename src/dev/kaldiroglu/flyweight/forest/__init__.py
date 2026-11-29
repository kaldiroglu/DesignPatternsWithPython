"""A forest in a game: ten thousand trees of two kinds, and the textures they need.

`problem` is the design without the pattern: every tree holds its name, its color and its
own copy of the texture, so ten thousand trees load ten thousand textures. `solution` is
the Flyweight: a `TreeType` holds what is true of a kind of tree, a `TreeFactory` makes one
per kind, and a `Tree` holds only its position and the shared type.
"""
