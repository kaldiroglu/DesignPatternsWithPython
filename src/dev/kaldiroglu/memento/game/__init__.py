"""A game checkpoint. A player has health, a position and an inventory. The game saves a
checkpoint and loads it when the player dies.

The promise of the story: loading gives back exactly what the player had at the checkpoint.

`common` holds the play that every stage runs and the function that prints a list.
`setters`, `history` and `copying` are the designs without the pattern, one module per
stage, and `copy_fix` is stage three with the quick fix. `solution` is the pattern: the
player makes a `Player.Checkpoint`, and the game keeps it without reading it.
"""
