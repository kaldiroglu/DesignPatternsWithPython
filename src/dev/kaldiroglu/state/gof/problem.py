"""Before the pattern: a TCP connection with a `match` on its own state in every request.

GoF's motivation (p. 305): a connection can be established, listening or closed, and it
answers each request differently in each state. Here every request is a `match` over the
three states, so the rules of one state are spread over five methods.
"""

from enum import Enum, auto

from dev.kaldiroglu.state.gof.common import listed


class _State(Enum):
    CLOSED = auto()
    LISTEN = auto()
    ESTABLISHED = auto()


class TCPConnection:
    """A connection that keeps its state in an enum and checks it in every request."""

    def __init__(self) -> None:
        self._state = _State.CLOSED
        self._log: list[str] = []

    @property
    def state(self) -> str:
        return self._state.name

    @property
    def log(self) -> tuple[str, ...]:
        """What the connection did, oldest first."""
        return tuple(self._log)

    def active_open(self) -> None:
        match self._state:
            case _State.CLOSED:
                self._log.append("send SYN")
                self._state = _State.ESTABLISHED
            case _State.LISTEN | _State.ESTABLISHED:
                self._log.append("ignored: active_open")

    def passive_open(self) -> None:
        match self._state:
            case _State.CLOSED:
                self._state = _State.LISTEN
            case _State.LISTEN | _State.ESTABLISHED:
                self._log.append("ignored: passive_open")

    def send(self, data: str) -> None:
        match self._state:
            case _State.LISTEN:
                self._log.append("send SYN, SYN-ACK")
                self._state = _State.ESTABLISHED
            case _State.ESTABLISHED:
                self._log.append(f"sent: {data}")
            case _State.CLOSED:
                self._log.append("ignored: send")

    def acknowledge(self) -> None:
        match self._state:
            case _State.ESTABLISHED:
                self._log.append("ACK")
            case _State.CLOSED | _State.LISTEN:
                self._log.append("ignored: acknowledge")

    def close(self) -> None:
        match self._state:
            case _State.ESTABLISHED:
                self._log.append("send FIN")
                self._state = _State.LISTEN
            case _State.CLOSED | _State.LISTEN:
                self._log.append("ignored: close")


def five_requests() -> None:
    """Before the pattern: one ignored request, an open, data, an acknowledgment and a close."""
    connection = TCPConnection()
    connection.acknowledge()
    connection.active_open()
    connection.send("hello")
    connection.acknowledge()
    connection.close()
    print(f"Log:   {listed(connection.log)}")
    print(f"State: {connection.state}")
