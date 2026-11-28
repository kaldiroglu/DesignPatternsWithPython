"""A publisher prints two magazines, and people and institutions subscribe to them.

`Publication` is the Subject: it adds and removes subscribers, and sends each new issue to
all of them. Newsweek and FourFourTwo are two `Publication` objects, made by the
`Publisher`; they differ only in their names, so they need no class of their own.
`Subscriber` is the Observer, and `IndividualSubscriber` and `InstitutionalSubscriber` are
the ConcreteObservers: one reads the issue, the other puts it on the shelf.
"""

from dataclasses import dataclass
from datetime import date
from typing import Protocol, runtime_checkable


@runtime_checkable
class Subscriber(Protocol):
    """The Observer: has a name and receives each new issue."""

    @property
    def name(self) -> str: ...

    def receive(self, publication: Publication) -> None: ...


class Publication:
    """The Subject: a magazine that sends each new issue to its subscribers.

    It sends to a copy of its list, so a subscriber that unsubscribes while it receives an
    issue does not cost the next subscriber that issue.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self.issue_date = ""
        self._subscribers: list[Subscriber] = []

    @property
    def issue(self) -> str:
        """The magazine's name and the date of its latest issue."""
        return f"{self.name} - {self.issue_date}"

    @property
    def subscribers(self) -> tuple[Subscriber, ...]:
        return tuple(self._subscribers)

    def add_subscriber(self, subscriber: Subscriber) -> None:
        self._subscribers.append(subscriber)

    def remove_subscriber(self, subscriber: Subscriber) -> None:
        self._subscribers.remove(subscriber)

    def publish(self, issue_date: str) -> None:
        """Brings out the issue of `issue_date` and sends it to every subscriber."""
        self.issue_date = issue_date
        for subscriber in list(self._subscribers):
            subscriber.receive(self)


@dataclass(frozen=True)
class IndividualSubscriber:
    """A ConcreteObserver: a person, who reads the issue."""

    name: str

    def receive(self, publication: Publication) -> None:
        self.read(publication)

    def read(self, publication: Publication) -> None:
        print(f"{self.name} is reading {publication.issue}")


@dataclass(frozen=True)
class InstitutionalSubscriber:
    """A ConcreteObserver: an institution, which puts the issue on its shelf."""

    name: str

    def receive(self, publication: Publication) -> None:
        self.put_on_shelf(publication)

    def put_on_shelf(self, publication: Publication) -> None:
        print(f"{publication.issue} is on the shelf of {self.name}")


class Publisher:
    """The client: prints Newsweek and FourFourTwo, each dated the day it comes out."""

    def __init__(self) -> None:
        self.newsweek = Publication("Newsweek")
        self.four_four_two = Publication("FourFourTwo")

    def publish(self, publication: Publication) -> None:
        print(f"\n New {publication.name} On The Way")
        publication.publish(date.today().isoformat())


def new_newsweek() -> None:
    """Akin and Sevgi read the new Newsweek, and BankOne puts it on the shelf."""
    publisher = Publisher()
    akin = IndividualSubscriber("Akin")
    publisher.newsweek.add_subscriber(akin)
    publisher.four_four_two.add_subscriber(akin)
    publisher.newsweek.add_subscriber(IndividualSubscriber("Sevgi"))
    publisher.newsweek.add_subscriber(InstitutionalSubscriber("BankOne"))
    publisher.publish(publisher.newsweek)
