"""Stage one: the order's status is four boolean flags.

Every method checks the flags it needs. It works, and every rule of the order can be found
in these four methods. What it costs:

- Four flags make sixteen combinations, and only five of them are real statuses. Nothing
  stops a bug from making an order that is both cancelled and shipped.
- Each method needs its own chain of `if` tests, and each chain must name every flag that
  matters to it.
"""

from dev.kaldiroglu.state.order.common import RequestRefusedError, listed


class FlagOrder:
    """Stage one: an order whose status is four flags."""

    def __init__(self) -> None:
        self.paid = False
        self.shipped = False
        self.delivered = False
        self.cancelled = False
        self._events: list[str] = []

    @property
    def events(self) -> tuple[str, ...]:
        """What happened to the order, oldest first."""
        return tuple(self._events)

    def pay(self) -> None:
        if self.cancelled or self.paid:
            raise RequestRefusedError("cannot pay this order")
        self.paid = True
        self._events.append("paid")

    def ship(self, tracking_number: str) -> None:
        if not self.paid or self.shipped or self.cancelled:
            raise RequestRefusedError("cannot ship this order")
        self.shipped = True
        self._events.append(f"shipped {tracking_number}")

    def deliver(self) -> None:
        if not self.shipped or self.delivered:
            raise RequestRefusedError("cannot deliver this order")
        self.delivered = True
        self._events.append("delivered")

    def cancel(self) -> None:
        if self.shipped or self.cancelled:
            raise RequestRefusedError("cannot cancel this order")
        self.cancelled = True
        self._events.append("cancelled, refund issued" if self.paid else "cancelled")


def stage_one() -> None:
    """Stage one: an order with four flags is paid, shipped and delivered."""
    flags = FlagOrder()
    flags.pay()
    flags.ship("TR-1")
    flags.deliver()
    print(f"Stage one, four flags:   {listed(flags.events)}")
