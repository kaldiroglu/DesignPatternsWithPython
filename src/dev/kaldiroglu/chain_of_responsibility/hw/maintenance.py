"""Homework 1: maintenance requests, and the developers who take them.

`Developer` is the Handler. A developer takes the requests it is suited for and passes the
rest to the next developer in line. The queue knows only the first developer, and never
which developer takes which kind of request.
"""

from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import final


class Kind(Enum):
    """The kind of a maintenance request."""

    BUG = auto()
    UI_CHANGE = auto()
    IMPROVEMENT = auto()
    PROJECT = auto()


@dataclass(frozen=True)
class Request:
    """A maintenance request: its kind, a title, and the estimated effort in days."""

    kind: Kind
    title: str
    days: int


@dataclass(eq=False)
class Developer(ABC):
    """The Handler: a developer, and the next developer in line."""

    name: str
    _next: Developer | None = field(default=None, init=False, repr=False)

    def then[D: Developer](self, developer: D) -> D:
        """Links the next developer and returns it, so a chain can be written in one line."""
        self._next = developer
        return developer

    @final
    def take(self, request: Request) -> str:
        """Who takes the request, from this developer on."""
        if self._suits(request):
            return f"{request.title} -> {self.name}"
        if self._next is None:
            return f"{request.title} -> nobody: back to the team lead"
        return self._next.take(request)

    @abstractmethod
    def _suits(self, request: Request) -> bool: ...


class BugFixer(Developer):
    """A ConcreteHandler: takes bugs."""

    def _suits(self, request: Request) -> bool:
        return request.kind is Kind.BUG


class UiDesigner(Developer):
    """A ConcreteHandler: takes UI changes."""

    def _suits(self, request: Request) -> bool:
        return request.kind is Kind.UI_CHANGE


class FeatureDeveloper(Developer):
    """A ConcreteHandler: takes improvements of up to ten days. A larger one goes on to the
    project team.
    """

    def _suits(self, request: Request) -> bool:
        return request.kind is Kind.IMPROVEMENT and request.days <= 10


class ProjectTeam(Developer):
    """A ConcreteHandler: takes projects, and improvements too large for one developer."""

    def _suits(self, request: Request) -> bool:
        return request.kind in (Kind.PROJECT, Kind.IMPROVEMENT)


class RequestQueue:
    """The Client: the queue from the homework. It knows only the first developer."""

    def __init__(self, first: Developer) -> None:
        self._first = first
        self._waiting: deque[Request] = deque()

    def add(self, request: Request) -> None:
        self._waiting.append(request)

    def process_all(self) -> list[str]:
        """Sends every waiting request along the chain, first in first out."""
        assignments = []
        while self._waiting:
            assignments.append(self._first.take(self._waiting.popleft()))
        return assignments


def five_requests() -> None:
    """Five requests through the queue; each goes along the chain to the one who takes it."""
    first = BugFixer("Ali")
    (first.then(UiDesigner("Zeynep"))
          .then(FeatureDeveloper("Kerem"))
          .then(ProjectTeam("the project team")))

    queue = RequestQueue(first)
    queue.add(Request(Kind.BUG, "Login fails", 1))
    queue.add(Request(Kind.IMPROVEMENT, "Faster search", 4))
    queue.add(Request(Kind.UI_CHANGE, "New logo", 2))
    queue.add(Request(Kind.IMPROVEMENT, "New report engine", 30))
    queue.add(Request(Kind.PROJECT, "Mobile app", 120))

    for assignment in queue.process_all():
        print(assignment)
