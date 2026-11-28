"""Homework 2: an auction that tells bidders about every new bid.

The homework question: what happens when a bidder decides to stop watching while it is
being told about a bid? It calls `unwatch` from inside its own update. If the auction
looped over its own list, the list would change during the loop, and the next watcher in
the list would be skipped. The auction loops over a copy, so the change takes effect from
the next bid.
"""

from typing import Protocol, runtime_checkable


@runtime_checkable
class BidListener(Protocol):
    """The Observer: a bidder who wants to know about new bids."""

    def new_bid(self, auction: Auction, bidder: str, amount: int) -> None: ...


class Auction:
    """The Subject: keeps the highest bid and tells every watcher about each new one."""

    def __init__(self) -> None:
        self._watchers: list[BidListener] = []
        self.highest = 0
        self.leader = "nobody"

    def watch(self, watcher: BidListener) -> None:
        self._watchers.append(watcher)

    def unwatch(self, watcher: BidListener) -> None:
        self._watchers.remove(watcher)

    @property
    def watcher_count(self) -> int:
        return len(self._watchers)

    def bid(self, bidder: str, amount: int) -> None:
        """Raises `ValueError` if the bid is not more than the highest one."""
        if amount <= self.highest:
            raise ValueError(f"{bidder} must bid more than {self.highest}")
        self.highest = amount
        self.leader = bidder
        for watcher in list(self._watchers):
            watcher.new_bid(self, bidder, amount)


class Bidder:
    """A ConcreteObserver with a budget. When another bidder goes over its budget, it stops
    watching, from inside its own update.
    """

    def __init__(self, name: str, budget: int) -> None:
        self.name = name
        self.budget = budget
        self._heard: list[str] = []

    def new_bid(self, auction: Auction, bidder: str, amount: int) -> None:
        self._heard.append(f"{bidder} {amount}")
        if bidder != self.name and amount > self.budget:
            self._heard.append(f"too much for {self.name}, stops watching")
            auction.unwatch(self)

    @property
    def heard(self) -> tuple[str, ...]:
        """What the bidder was told, oldest first."""
        return tuple(self._heard)


def _listed(items: tuple[str, ...]) -> str:
    return f"[{', '.join(items)}]"


def three_bids() -> None:
    """Two bidders watch; Deniz stops watching from inside the update, and nothing fails."""
    auction = Auction()
    ayse, deniz = Bidder("Ayse", 500), Bidder("Deniz", 200)
    auction.watch(ayse)
    auction.watch(deniz)
    auction.bid("Deniz", 150)
    auction.bid("Ayse", 250)
    auction.bid("Ayse", 300)
    print(f"Ayse heard:  {_listed(ayse.heard)}")
    print(f"Deniz heard: {_listed(deniz.heard)}")
    print(f"Leader: {auction.leader} at {auction.highest}, "
          f"watchers left: {auction.watcher_count}")
