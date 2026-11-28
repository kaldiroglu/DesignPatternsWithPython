"""GoF's design: a TCP connection that passes each request to its state object.

`TCPConnection` is the Context, `TCPState` the State, and `TCPClosed`, `TCPListen` and
`TCPEstablished` the ConcreteStates. A state has no data, so one object of each serves
every connection: `CLOSED`, `LISTEN` and `ESTABLISHED`. That is GoF implementation issue 3
(creating and destroying State objects): create a state once and share it, when it holds
nothing of its own. GoF make each state a Singleton; in Python a module-level object is
the usual way to have one.
"""

from abc import ABC, abstractmethod

from dev.kaldiroglu.state.gof import problem
from dev.kaldiroglu.state.gof.common import listed


class TCPConnection:
    """The Context: GoF's `TCPConnection`.

    It holds one `TCPState` and passes every request to it, with itself, so that the state
    can change it. `_change_state` starts with an underscore: only the states call it. In
    C++ GoF make `TCPState` a friend of the connection for the same reason.
    """

    def __init__(self) -> None:
        self._state: TCPState = CLOSED
        self._log: list[str] = []

    @property
    def state(self) -> str:
        return self._state.name

    @property
    def log(self) -> tuple[str, ...]:
        """What the connection did, oldest first."""
        return tuple(self._log)

    def active_open(self) -> None:
        self._state.active_open(self)

    def passive_open(self) -> None:
        self._state.passive_open(self)

    def send(self, data: str) -> None:
        self._state.send(self, data)

    def acknowledge(self) -> None:
        self._state.acknowledge(self)

    def close(self) -> None:
        self._state.close(self)

    def _change_state(self, next_state: TCPState) -> None:
        self._state = next_state

    def _record(self, line: str) -> None:
        self._log.append(line)


class TCPState(ABC):
    """The State: GoF's `TCPState`.

    An abstract base class, because it gives every request a default: ignore it. Each
    concrete state overrides only the requests it answers, and gives its name, which is the
    one abstract member. That is how GoF write it.
    `__slots__ = ()` here and in every state means a state object cannot hold data.
    """

    __slots__ = ()

    @property
    @abstractmethod
    def name(self) -> str:
        """The state's name, as the connection reports it."""

    def active_open(self, connection: TCPConnection) -> None:
        connection._record("ignored: active_open")

    def passive_open(self, connection: TCPConnection) -> None:
        connection._record("ignored: passive_open")

    def send(self, connection: TCPConnection, data: str) -> None:
        connection._record("ignored: send")

    def acknowledge(self, connection: TCPConnection) -> None:
        connection._record("ignored: acknowledge")

    def close(self, connection: TCPConnection) -> None:
        connection._record("ignored: close")

    def _change_state(self, connection: TCPConnection, next_state: TCPState) -> None:
        """GoF's protected `ChangeState`: a state tells the connection which state is next."""
        connection._change_state(next_state)


class TCPClosed(TCPState):
    """A ConcreteState: no connection. It opens actively or passively."""

    __slots__ = ()
    name = "CLOSED"

    def active_open(self, connection: TCPConnection) -> None:
        connection._record("send SYN")
        self._change_state(connection, ESTABLISHED)

    def passive_open(self, connection: TCPConnection) -> None:
        self._change_state(connection, LISTEN)


class TCPListen(TCPState):
    """A ConcreteState: waiting for the other side. Sending opens the connection."""

    __slots__ = ()
    name = "LISTEN"

    def send(self, connection: TCPConnection, data: str) -> None:
        connection._record("send SYN, SYN-ACK")
        self._change_state(connection, ESTABLISHED)


class TCPEstablished(TCPState):
    """A ConcreteState: the connection is open. It sends data, acknowledges, and closes."""

    __slots__ = ()
    name = "ESTABLISHED"

    def send(self, connection: TCPConnection, data: str) -> None:
        connection._record(f"sent: {data}")

    def acknowledge(self, connection: TCPConnection) -> None:
        connection._record("ACK")

    def close(self, connection: TCPConnection) -> None:
        connection._record("send FIN")
        self._change_state(connection, LISTEN)


CLOSED = TCPClosed()
LISTEN = TCPListen()
ESTABLISHED = TCPEstablished()


def five_requests() -> None:
    """GoF's design: the same five requests, with the state before and after the open."""
    connection = TCPConnection()
    print(f"State at the start: {connection.state}")
    connection.acknowledge()
    connection.active_open()
    print(f"State after active_open: {connection.state}")
    connection.send("hello")
    connection.acknowledge()
    connection.close()
    print(f"Log:   {listed(connection.log)}")
    print(f"State: {connection.state}")


def both_logs() -> None:
    """The same requests through both versions: the two logs are the same."""
    before = problem.TCPConnection()
    after = TCPConnection()
    for connection in (before, after):
        connection.acknowledge()
        connection.active_open()
        connection.send("hello")
        connection.acknowledge()
        connection.close()
    print(f"Switch:       {listed(before.log)} -> {before.state}")
    print(f"State objects: {listed(after.log)} -> {after.state}")
