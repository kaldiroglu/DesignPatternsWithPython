"""The door without the pattern: one boolean, and one `if` in each method.

Two states and two requests are clear code like this. The door is too small to need the
pattern; it is here to show who changes the state when the pattern is used.
"""

from dataclasses import dataclass

from dev.kaldiroglu.state.door.common import story


@dataclass
class Door:
    """A door that is open or closed. Opening an open door changes nothing."""

    is_open: bool

    def open(self) -> None:
        if not self.is_open:
            self.is_open = True
        else:
            print("Door is already open.")

    def close(self) -> None:
        if self.is_open:
            self.is_open = False
        else:
            print("Door is already closed.")


def open_and_close() -> None:
    """The door without the pattern: a boolean and an if in each method."""
    story(Door(is_open=False))
