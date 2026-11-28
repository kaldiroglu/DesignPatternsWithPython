"""GoF's compiler example (Design Patterns, pp. 331-344): a program kept as a tree of nodes,
with three jobs run over it: type checking, code generation and pretty-printing.

`problem` is the tree before the pattern: every node class does every job. `solution` is
the pattern: the nodes only accept a visitor, and each job is one visitor class.
"""
