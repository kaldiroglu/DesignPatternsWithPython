"""A checkout that taxes books, food and electronics, each at its own rate, and later a gift
card, which carries no tax and is not shipped.

`common` holds the items of stages two and three, the shop's rates and the sample cart.
`methods`, `dispatch` and `type_tests` are the three designs without the pattern, one
module per stage. `solution` is the pattern: items that accept an `ItemVisitor`, and one
visitor for each operation. `matching` gives the same check without the pattern: a union
of item classes and a `match` statement.
"""
