"""What the three doors share: the story each run prints, from a closed door."""

from typing import Protocol


class Openable(Protocol):
    """Anything the story can open and close: each of the three doors."""

    def open(self) -> None: ...

    def close(self) -> None: ...

    @property
    def is_open(self) -> bool: ...


def story(door: Openable) -> None:
    """Closes a closed door, opens it twice, then closes, opens and closes it twice."""
    print(f"Initial: {door.is_open}")
    door.close()
    print(f"After close(): {door.is_open}")
    door.open()
    print(f"After open(): {door.is_open}")
    door.open()
    print(f"After open(): {door.is_open}")
    door.close()
    print(f"After close(): {door.is_open}")
    door.open()
    print(f"After open(): {door.is_open}")
    door.close()
    print(f"After close(): {door.is_open}")
    door.close()
    print(f"After close(): {door.is_open}")
