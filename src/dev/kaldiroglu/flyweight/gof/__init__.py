"""GoF's own example of the pattern: a document editor whose characters are shared glyphs
(Flyweight, pp. 195-206).

`glyphs` holds the glyph classes, the font, the glyph context that keeps the extrinsic
state, the window, and the factory. `document` builds the two-line sample document both
runs use, and holds the runs.
"""
