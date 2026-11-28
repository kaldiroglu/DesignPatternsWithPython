"""Homework 3: an inbox shown in several places: a badge with the unread count, a list of
subjects, and a pop-up notification.

The homework question: should the inbox push the new message, or only say "something
changed" and let each view pull what it needs? Here it pushes the message, because every
view needs it and the message is small. The badge pulls the count, because the count is
not in the message. Both styles in one subject: GoF implementation issue 6 (avoiding
observer-specific update protocols: the push and pull models).
"""

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Message:
    """A new message: who sent it, and its subject."""

    sender: str
    subject: str


type View = Callable[[Message], None]
"""A view: any function that takes a message."""


class Inbox:
    """The Subject: pushes every new message to its views, and keeps the unread count."""

    def __init__(self) -> None:
        self._messages: list[Message] = []
        self._views: list[View] = []
        self.unread = 0

    def on_new_message(self, view: View) -> None:
        self._views.append(view)

    def receive(self, message: Message) -> None:
        self._messages.append(message)
        self.unread += 1
        for view in list(self._views):
            view(message)

    def read_all(self) -> None:
        self.unread = 0


def three_views() -> None:
    """Three views of one inbox, each a lambda; the badge also pulls the unread count."""
    inbox = Inbox()
    subjects: list[str] = []
    inbox.on_new_message(lambda message: print(f"Badge: {inbox.unread} unread"))
    inbox.on_new_message(lambda message: subjects.append(message.subject))
    inbox.on_new_message(lambda message: print(f"Pop-up: new message from {message.sender}"))
    inbox.receive(Message("Ayse", "Meeting at ten"))
    inbox.receive(Message("Deniz", "October sales"))
    print(f"List: [{', '.join(subjects)}]")
    inbox.read_all()
    print(f"After reading all: {inbox.unread} unread")
