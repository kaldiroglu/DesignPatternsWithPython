"""What the chat runs share: a list printed as the slides show it."""

from collections.abc import Iterable


def listed(items: Iterable[str]) -> str:
    """The items in square brackets, separated by commas: `[Burak, Mert, Can]`."""
    return f"[{', '.join(items)}]"
