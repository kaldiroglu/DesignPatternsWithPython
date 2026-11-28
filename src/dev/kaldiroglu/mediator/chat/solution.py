"""The pattern: a `ChatRoom` decides who receives each message.

A participant knows the room and never another participant. Every rule about who receives
what is in the room: a message to everyone goes to all but the sender, a private message
goes to its receiver only, and nobody receives from someone they blocked. A guest written
later gets only what the room sends it, so it cannot show what was not meant for it.

There is one room and no base class above it: GoF implementation issue 1 (omitting the
abstract Mediator class) says none is needed when the colleagues work with one mediator.
"""

from collections import defaultdict
from typing import Protocol, runtime_checkable

from dev.kaldiroglu.mediator.chat import bus, direct
from dev.kaldiroglu.mediator.chat.bus import Message
from dev.kaldiroglu.mediator.chat.common import listed


@runtime_checkable
class Participant(Protocol):
    """The Colleague: someone in the chat. The room calls `receive`; nothing else does."""

    name: str

    def receive(self, sender: str, text: str) -> None: ...


class ChatRoom:
    """The Mediator: the only way one participant reaches another."""

    def __init__(self) -> None:
        self._participants: dict[str, Participant] = {}
        self._blocks: defaultdict[str, set[str]] = defaultdict(set)
        self._deliveries: list[str] = []

    def join(self, participant: Participant) -> None:
        self._participants[participant.name] = participant

    def block(self, blocker: str, blocked: str) -> None:
        self._blocks[blocker].add(blocked)

    def say(self, sender: str, text: str) -> None:
        """Delivers the text to everyone but the sender and those who blocked the sender."""
        for participant in self._participants.values():
            if participant.name != sender and not self._has_blocked(participant.name, sender):
                self._deliver(participant, sender, text)

    def whisper(self, sender: str, to: str, text: str) -> None:
        """Delivers the text to one participant, unless that participant blocked the sender."""
        participant = self._participants.get(to)
        if participant is not None and not self._has_blocked(to, sender):
            self._deliver(participant, f"{sender} (private)", text)

    def _has_blocked(self, blocker: str, sender: str) -> bool:
        return sender in self._blocks.get(blocker, ())

    def _deliver(self, participant: Participant, sender: str, text: str) -> None:
        self._deliveries.append(participant.name)
        participant.receive(sender, text)

    @property
    def deliveries(self) -> tuple[str, ...]:
        """The participants each message was delivered to, in order."""
        return tuple(self._deliveries)


class Member:
    """A ConcreteColleague: a team member. It talks only to the room."""

    def __init__(self, name: str, room: ChatRoom) -> None:
        self.name = name
        self._room = room
        self._shown: list[str] = []
        room.join(self)

    def say(self, text: str) -> None:
        self._room.say(self.name, text)

    def whisper(self, to: str, text: str) -> None:
        self._room.whisper(self.name, to, text)

    def block(self, other: str) -> None:
        self._room.block(self.name, other)

    def receive(self, sender: str, text: str) -> None:
        self._shown.append(f"{sender}: {text}")

    @property
    def shown(self) -> tuple[str, ...]:
        return tuple(self._shown)


class Guest:
    """A ConcreteColleague written later: a guest. Like the guest client of stage three, it
    shows whatever it receives and checks nothing. But here it receives only what the room
    decided to send it.
    """

    def __init__(self, name: str, room: ChatRoom) -> None:
        self.name = name
        self._shown: list[str] = []
        room.join(self)

    def receive(self, sender: str, text: str) -> None:
        self._shown.append(f"{sender}: {text}")

    @property
    def shown(self) -> tuple[str, ...]:
        return tuple(self._shown)


def chat_room() -> None:
    """The pattern on its own: a private message, then a block, and what everyone has."""
    room = ChatRoom()
    elif_ = Member("Elif", room)
    burak = Member("Burak", room)
    mert = Member("Mert", room)
    can = Guest("Can", room)

    def print_everyone() -> None:
        print(f"delivered to {listed(room.deliveries)}")
        print(f"Elif shows {listed(elif_.shown)}")
        print(f"Burak shows {listed(burak.shown)}")
        print(f"Mert shows {listed(mert.shown)}")
        print(f"Can shows {listed(can.shown)}")
        print()

    elif_.whisper("Mert", "Your review is late.")
    print("Elif sends Mert a private message:")
    print_everyone()

    mert.block("Burak")
    burak.say("Lunch at one?")
    print("Mert blocks Burak; Burak says something to everyone:")
    print_everyone()


def references() -> None:
    """Counts the references of stage one: four members who all hold each other."""
    team = direct.team_of_four()
    held = sum(member.references for member in team)
    print(f"Stage one: {len(team)} members hold {held} references to each other.")


def two_ways() -> None:
    """The same private message through the bus of stage three and through the room."""
    message_bus, _, burak_client, mert_client, can_client = bus.team_on_a_bus()
    message_bus.publish(Message("Elif", "Mert", "Your review is late."))
    print("Stage three: Elif sends Mert a private message.")
    print(f"  delivered to: {listed(message_bus.deliveries)}")
    print(f"  Mert shows:   {listed(mert_client.shown)}")
    print(f"  Burak shows:  {listed(burak_client.shown)}")
    print(f"  Can shows:    {listed(can_client.shown)}")

    room = ChatRoom()
    elif_ = Member("Elif", room)
    burak = Member("Burak", room)
    mert = Member("Mert", room)
    can = Guest("Can", room)
    elif_.whisper("Mert", "Your review is late.")
    print("Chat room: Elif sends Mert a private message.")
    print(f"  delivered to: {listed(room.deliveries)}")
    print(f"  Mert shows:   {listed(mert.shown)}")
    print(f"  Can shows:    {listed(can.shown)}")

    mert.block("Burak")
    burak.say("Lunch at one?")
    print("Mert blocks Burak; Burak says something to everyone.")
    print(f"  Elif shows:   {listed(elif_.shown)}")
    print(f"  Mert shows:   {listed(mert.shown)}")
    print(f"  Can shows:    {listed(can.shown)}")
