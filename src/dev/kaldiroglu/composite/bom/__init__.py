"""A bicycle's bill of materials: what a product is made of, and what it costs, weighs and
contains at every level.

`domain` holds the money type and the catalog figures both designs build from. `problem` is
the design without the pattern: a part and an assembly with no common type, and three
functions that each walk both child lists; `naive_catalog` builds the bicycle in that design
and holds its runs. `solution` and `assembly` are the Composite: `BomComponent`, `Part`,
`Service` and `BomLine`, then `Assembly`. `product_catalog` builds the bicycle with it and
holds the runs that ask it questions.
"""
