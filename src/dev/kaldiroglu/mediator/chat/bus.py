"""Stage three: a message bus. Clients publish to it and subscribe to it; no client knows
another.

The bus delivers every message to every subscriber except the sender. Each client then
decides what to show. So the decision "who may read this" is made by the receivers, and it
is only as good as the least careful client. `GuestClient`, written later by another team,
does not check who a message is for, and shows a private message to the wrong person.
"""

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.mediator.chat.common import listed


@dataclass(frozen=True)
class Message:
    """A message on the bus. `to` is `None` for a message to everyone."""

    sender: str
    to: str | None
    text: str

    @property
    def is_private(self) -> bool:
        return self.to is not None


@runtime_checkable
class Client(Protocol):
    """Anything that subscribes to the bus."""

    name: str

    def on_message(self, message: Message) -> None: ...


@dataclass(eq=False)
class ChatClient:
    """The team's own client. It shows a private message only if it is addressed to it."""

    name: str
    _shown: list[str] = field(default_factory=list, init=False, repr=False)

    def on_message(self, message: Message) -> None:
        if message.is_private and message.to != self.name:
            return                                  # not for me
        private = " (private)" if message.is_private else ""
        self._shown.append(f"{message.sender}{private}: {message.text}")

    @property
    def shown(self) -> tuple[str, ...]:
        return tuple(self._shown)


@dataclass(eq=False)
class GuestClient:
    """A client for guests, written later by another team. It shows what the bus gives it.

    It does not check `to`, so it shows private messages meant for someone else. Nothing
    fails: the bus delivered the message, and the client displayed it.
    """

    name: str
    _shown: list[str] = field(default_factory=list, init=False, repr=False)

    def on_message(self, message: Message) -> None:
        self._shown.append(f"{message.sender}: {message.text}")

    @property
    def shown(self) -> tuple[str, ...]:
        return tuple(self._shown)


class MessageBus:
    """Stage three: delivers every message to every subscriber except the sender."""

    def __init__(self) -> None:
        self._subscribers: list[Client] = []
        self._deliveries: list[str] = []

    def subscribe(self, client: Client) -> None:
        self._subscribers.append(client)

    def publish(self, message: Message) -> None:
        for client in tuple(self._subscribers):
            if client.name != message.sender:
                self._deliveries.append(client.name)
                client.on_message(message)

    @property
    def deliveries(self) -> tuple[str, ...]:
        """The clients each message was delivered to, in order."""
        return tuple(self._deliveries)


def team_on_a_bus() -> tuple[MessageBus, ChatClient, ChatClient, ChatClient, GuestClient]:
    """A bus with the clients of Elif, Burak and Mert, and Can's guest client."""
    bus = MessageBus()
    elif_, burak, mert = ChatClient("Elif"), ChatClient("Burak"), ChatClient("Mert")
    can = GuestClient("Can")
    for client in (elif_, burak, mert, can):
        bus.subscribe(client)
    return bus, elif_, burak, mert, can


def stage_three() -> None:
    """Stage three: Elif's private message to Mert goes to every client; Can's shows it."""
    bus, _, burak, mert, can = team_on_a_bus()

    bus.publish(Message("Elif", "Mert", "Your review is late."))

    print(f"Delivered to: {listed(bus.deliveries)}")
    print(f"Mert shows:   {listed(mert.shown)}")
    print(f"Burak shows:  {listed(burak.shown)}")
    print(f"Can shows:    {listed(can.shown)}  (a private message for Mert)")
