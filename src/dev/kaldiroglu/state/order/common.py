"""What every design of the order shares: the error a refused request raises, and how a run
prints a list of events.
"""

from collections.abc import Iterable


class RequestRefusedError(RuntimeError):
    """The order's status does not allow the request. The order did not change."""


def listed(items: Iterable[object]) -> str:
    """The items in square brackets, separated by commas, each as `str` shows it."""
    return f"[{', '.join(map(str, items))}]"
