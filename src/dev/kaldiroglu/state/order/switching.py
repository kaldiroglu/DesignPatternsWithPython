"""Stage two: one status, and a `match` on it in every method.

This is better than stage one. The order has exactly one status, so an order that is both
cancelled and shipped cannot exist. Each `match` names every status and has no wildcard
case. When a status is added, a type checker that checks match statements for missing
cases (pyright, with `reportMatchNotExhaustive` on) reports every `match` that does not
name it. Python itself does not check this when the program runs.

What it costs: the rules of one status are spread over every method. To read what a paid
order may do, you read four `match` statements. A new status is an edit to all four.
"""

from enum import Enum, auto

from dev.kaldiroglu.state.order.common import RequestRefusedError


class Status(Enum):
    """Stage two's statuses. The order holds one of them, so it has exactly one status."""

    PLACED = auto()
    PAID = auto()
    SHIPPED = auto()
    DELIVERED = auto()
    CANCELLED = auto()


class SwitchingOrder:
    """Stage two: an order with one status attribute, and a `match` on it in every method."""

    def __init__(self) -> None:
        self._status = Status.PLACED
        self._events: list[str] = []

    @property
    def status(self) -> Status:
        return self._status

    @property
    def events(self) -> tuple[str, ...]:
        """What happened to the order, oldest first."""
        return tuple(self._events)

    def pay(self) -> None:
        match self._status:
            case Status.PLACED:
                self._move(Status.PAID, "paid")
            case Status.PAID | Status.SHIPPED | Status.DELIVERED | Status.CANCELLED:
                self._refuse("pay")

    def ship(self, tracking_number: str) -> None:
        match self._status:
            case Status.PAID:
                self._move(Status.SHIPPED, f"shipped {tracking_number}")
            case Status.PLACED | Status.SHIPPED | Status.DELIVERED | Status.CANCELLED:
                self._refuse("ship")

    def deliver(self) -> None:
        match self._status:
            case Status.SHIPPED:
                self._move(Status.DELIVERED, "delivered")
            case Status.PLACED | Status.PAID | Status.DELIVERED | Status.CANCELLED:
                self._refuse("deliver")

    def cancel(self) -> None:
        match self._status:
            case Status.PLACED:
                self._move(Status.CANCELLED, "cancelled")
            case Status.PAID:
                self._move(Status.CANCELLED, "cancelled, refund issued")
            case Status.SHIPPED | Status.DELIVERED | Status.CANCELLED:
                self._refuse("cancel")

    def _move(self, next_status: Status, event: str) -> None:
        self._events.append(event)
        self._status = next_status

    def _refuse(self, action: str) -> None:
        raise RequestRefusedError(f"cannot {action} a {self._status.name.lower()} order")


def stage_two() -> None:
    """Stage two: the match refuses to cancel a shipped order."""
    switching = SwitchingOrder()
    switching.pay()
    switching.ship("TR-1")
    try:
        switching.cancel()
    except RequestRefusedError as refused:
        print(f"Stage two, one switch:   {refused}")
