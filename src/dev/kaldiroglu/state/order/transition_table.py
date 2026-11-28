"""The order as a finite state machine: a table read from the states, not written by hand.

A row is a state, a column is an event, and a cell is the state the order is in after that
event. A dash means the state refuses the event. Each cell puts a new order into the row's
state, sends the column's event, and reads the state that comes back.
"""

from dev.kaldiroglu.state.order.common import RequestRefusedError
from dev.kaldiroglu.state.order.solution import Order, Shipped

STATES = ("placed", "paid", "shipped", "delivered", "cancelled")
EVENTS = ("pay", "ship", "fail_delivery", "deliver", "cancel")


def order_in(state: str) -> Order:
    """A new order, moved into the named state through its own events."""
    order = Order()
    match state:
        case "placed":
            pass
        case "paid":
            order.pay()
        case "shipped":
            order.pay()
            order.ship("TR-1")
        case "delivered":
            order.pay()
            order.ship("TR-1")
            order.deliver()
        case "cancelled":
            order.cancel()
        case _:
            raise ValueError(f"no state {state}")
    return order


def send(order: Order, event: str) -> None:
    """Sends the named event to the order."""
    match event:
        case "pay":
            order.pay()
        case "ship":
            order.ship("TR-1")
        case "fail_delivery":
            order.fail_delivery()
        case "deliver":
            order.deliver()
        case "cancel":
            order.cancel()
        case _:
            raise ValueError(f"no event {event}")


def cell(state: str, event: str) -> str:
    """The next state after the event, or "-" when it is refused. When the event keeps the
    order in the same state, it is sent again, to find the attempt that moves it on.
    """
    order = order_in(state)
    try:
        send(order, event)
        if order.state.name != state:
            return order.state.name
        for attempt in range(2, Shipped.MAX_ATTEMPTS + 1):
            send(order, event)
            if order.state.name != state:
                return f"{state}; {order.state.name} on attempt {attempt}"
        return state
    except RequestRefusedError:
        return "-"


def table() -> list[list[str]]:
    """The header row, then one row per state: its name and a cell per event."""
    rows = [["", *EVENTS]]
    for state in STATES:
        rows.append([state, *(cell(state, event) for event in EVENTS)])
    return rows


def transition_table() -> None:
    """Prints the order's state machine as a table: a row per state, a column per event."""
    rows = table()
    widths = [max(map(len, column)) for column in zip(*rows)]
    for row in rows:
        print("".join(f"{text:<{width + 2}}" for text, width in zip(row, widths)).rstrip())
