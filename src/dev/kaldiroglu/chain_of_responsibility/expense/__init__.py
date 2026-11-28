"""Who approves an expense. Elif leads the team (up to 1,000), Burak manages (10,000), Cem
directs (50,000) and Deniz is the CFO (200,000).

The promise of the story: every expense is approved by someone with enough authority, and
never by the person who spent it.

`common` holds the expense and the six sample expenses. `one_method`, `approver_chain`,
`limit_table` and `skipping_table` are the designs without the pattern, one module per
stage. `solution` is the pattern: a chain of `ExpenseHandler` links, each with a link to the
next one. `list_chain` is the same chain kept as a list, walked by one loop.
"""
