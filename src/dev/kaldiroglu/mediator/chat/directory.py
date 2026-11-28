"""Stage two: the members find each other through one shared `Directory`.

A new member is added in one place. But every member still sends to the others itself, so
every sender must apply the rules: skip itself, and skip anyone who has blocked it. The
rules are in the sending code of every kind of member.
"""

from collections.abc import Iterator

from dev.kaldiroglu.mediator.chat.common import listed


class Directory:
    """One shared list of members. A new member is added once, here."""

    def __init__(self) -> None:
        self._members: list[Member] = []

    def add(self, member: Member) -> None:
        self._members.append(member)

    def __iter__(self) -> Iterator[Member]:
        return iter(tuple(self._members))

    def __len__(self) -> int:
        return len(self._members)

    def find(self, name: str) -> Member | None:
        """The member with this name, or `None` if nobody has it."""
        return next((member for member in self._members if member.name == name), None)


class Member:
    """A member who sends to the others through the directory, and applies the rules."""

    def __init__(self, name: str, directory: Directory) -> None:
        self.name = name
        self._directory = directory
        self._blocked: set[str] = set()
        self._inbox: list[str] = []
        directory.add(self)

    def block(self, other: str) -> None:
        self._blocked.add(other)

    def say(self, text: str) -> None:
        for other in self._directory:
            if other is not self and self.name not in other._blocked:   # the rules, in the sender
                other._receive(self.name, text)

    def whisper(self, to: str, text: str) -> None:
        other = self._directory.find(to)
        if other is not None and self.name not in other._blocked:
            other._receive(f"{self.name} (private)", text)

    def _receive(self, sender: str, text: str) -> None:
        self._inbox.append(f"{sender}: {text}")

    @property
    def inbox(self) -> tuple[str, ...]:
        return tuple(self._inbox)


def stage_two() -> None:
    """Stage two: three members share a directory, and Mert blocks Burak."""
    directory = Directory()
    elif_ = Member("Elif", directory)
    burak = Member("Burak", directory)
    mert = Member("Mert", directory)
    mert.block("Burak")

    burak.say("Lunch at one?")
    burak.whisper("Mert", "Are you there?")
    elif_.whisper("Mert", "Your review is late.")

    print(f"Members in the directory: {len(directory)}")
    print(f"Elif's inbox: {listed(elif_.inbox)}")
    print(f"Mert's inbox: {listed(mert.inbox)}  (Burak is blocked)")
    print("The block is checked in Member.say and Member.whisper, by the sender.")
