"""An online order: placed, paid, shipped, delivered or cancelled, with three delivery
attempts per shipment.

`common` holds the error a refused request raises. `flags`, `switching` and `enum_states`
are the three designs without the pattern, one module per stage. `solution` is the
pattern: an `Order` that forwards each request to its state, and the five states.
`transition_table` prints the order's state machine, read from the states.
"""
