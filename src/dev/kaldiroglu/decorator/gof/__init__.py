"""GoF's own two examples of the Decorator, each written twice: by subclassing and by
decorating.

The text view of the Motivation (p. 175): `canvas` holds the grid both designs draw on,
`visual_problem` the subclasses, `visual_solution` the border and scroll decorators, and
`skin_and_guts` GoF implementation issue 4 (changing the skin of an object versus changing
its guts) on the border. The streams of Known Uses (pp. 183-184): `stream_common` holds the
`Stream` base class and the two transformations, `stream_problem` the subclasses and
`stream_solution` the compressing and 7-bit decorators. `both` runs the two examples in
order.
"""
