"""A Turkish appliance on an American socket, and every way of writing the adapter that
GoF's chapter describes.

`domain` holds the two sides, which do not know each other. `problem1` and `problem2` are
the two designs without the pattern. `power_adapter1` and `power_adapter2` are object
adapters, `class_adapter` is the class adapter, and `two_way` is an adapter that is both
sides at once. `pluggable_common` holds what the three pluggable adapters share, and
`pluggable_abstract`, `pluggable_delegate` and `pluggable_functions` are GoF's three ways
to write one.
"""
