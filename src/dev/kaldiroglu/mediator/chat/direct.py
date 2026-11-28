"""Stage one: every member holds every other member.

Messages go straight from sender to receiver, and a private message reaches only its
receiver. But each member keeps its own list of the others. Four members hold twelve
references between them, and a fifth member must be added to four lists. A member who was
not told about the new one never sends to them.
"""

from itertools import combinations

from dev.kaldiroglu.mediator.chat.common import listed


class Member:
    """A member of the team, with its own list of the other members."""

    def __init__(self, name: str) -> None:
        self.name = name
        self._others: list[Member] = []
        self._inbox: list[str] = []

    def meet(self, other: Member) -> None:
        """Both members add each other."""
        self._others.append(other)
        other._others.append(self)

    def say(self, text: str) -> None:
        """Sends the text to every member this member knows."""
        for other in self._others:
            other._receive(self.name, text)

    def whisper(self, to: Member, text: str) -> None:
        """Sends a private message straight to one member."""
        to._receive(f"{self.name} (private)", text)

    def _receive(self, sender: str, text: str) -> None:
        self._inbox.append(f"{sender}: {text}")

    @property
    def references(self) -> int:
        """How many other members this member holds."""
        return len(self._others)

    @property
    def inbox(self) -> tuple[str, ...]:
        return tuple(self._inbox)


def team_of_four() -> list[Member]:
    """Elif, Burak, Mert and Selin, and every two of them have met."""
    team = [Member("Elif"), Member("Burak"), Member("Mert"), Member("Selin")]
    for one, other in combinations(team, 2):
        one.meet(other)
    return team


def stage_one() -> None:
    """Stage one: four members hold each other; Can joins, and only Elif is told."""
    team = team_of_four()
    elif_, burak, mert, _ = team
    print(f"References held by four members: {sum(m.references for m in team)}")

    elif_.whisper(mert, "Your review is late.")
    print(f"Mert's inbox:  {listed(mert.inbox)}")
    print(f"Burak's inbox: {listed(burak.inbox)}")

    can = Member("Can")
    elif_.meet(can)                      # only Elif is told about Can
    burak.say("Lunch at one?")
    elif_.say("Hello")
    print(f"Can's inbox:   {listed(can.inbox)}  (Burak's lunch message is missing)")
