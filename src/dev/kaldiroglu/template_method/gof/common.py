"""What both versions of GoF's example print with."""

from collections.abc import Iterable


def listed(items: Iterable[object]) -> str:
    """The items in square brackets, separated by commas, each as `str` shows it."""
    return f"[{', '.join(map(str, items))}]"
