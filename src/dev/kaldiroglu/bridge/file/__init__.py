"""Two departments keep documents under different retention rules, and three vendors store
them. Neither list depends on the other.

`stores` holds the two axes, the three vendor services and the document the stages save.
`switching`, `class_per_pair` and `inherited_store` are the three designs without the
pattern. `solution` is the Bridge: a file manager holds a document store.
"""
