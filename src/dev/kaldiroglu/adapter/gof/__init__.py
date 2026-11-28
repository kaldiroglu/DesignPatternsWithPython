"""GoF's own Adapter example: a drawing editor (Design Patterns, pp. 139-150).

The editor works with every graphic through `Shape`. A `TextView` already displays and
edits text, but it does not have the members of `Shape`. `TextShape` adapts it.

`common` holds the editor's types and the `TextView`. `object_adapter` is the `TextShape`
that holds a `TextView`, `class_adapter` is the `TextShape` that inherits from it, and
`pluggable` is one adapter class that takes its adaptation as functions. `editor` is the
client, the drawing editor.
"""
