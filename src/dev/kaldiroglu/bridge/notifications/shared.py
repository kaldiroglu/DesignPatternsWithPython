"""A variation: many notifications share one channel object.

GoF implementation issue 3 (sharing implementors): GoF share a body among several handles
with a reference count. A channel is usually expensive: an SMTP connection, an HTTP
client, a vendor session. Nothing in the pattern says that every notification needs its
own, so several notifications can hold the same channel object.

`PooledChannel` makes the sharing visible: it counts the notifications that use it and the
messages that go through it. The cost: a shared channel is shared state. It must be safe
to use from several threads, its failures are everybody's failures, and it cannot hold
anything that belongs to one notification. GoF consequence 3 (hiding implementation
details from clients): whoever holds the notification does not see the sharing.
"""

import threading
from typing import Self

from dev.kaldiroglu.bridge.notifications.classic import (
    DigestNotification,
    EmailChannel,
    Notification,
    NotificationChannel,
    SimpleNotification,
    UrgentNotification,
)
from dev.kaldiroglu.bridge.notifications.domain import (
    ChannelKind,
    Recipient,
    TransportLog,
    Transports,
    heading,
    section,
    short_message,
)


class PooledChannel:
    """A channel that passes every request to the channel it wraps, and counts its users
    and its messages. Both counts change under a lock."""

    def __init__(self, delegate: NotificationChannel) -> None:
        self._delegate = delegate
        self._lock = threading.Lock()
        self._users = 0
        self._messages = 0

    def acquire(self) -> Self:
        """Called when a notification starts to use this channel."""
        with self._lock:
            self._users += 1
        return self

    @property
    def users(self) -> int:
        return self._users

    @property
    def messages_sent(self) -> int:
        return self._messages

    @property
    def name(self) -> str:
        return self._delegate.name

    @property
    def max_body_length(self) -> int:
        return self._delegate.max_body_length

    @property
    def supports_subject(self) -> bool:
        return self._delegate.supports_subject

    def address_of(self, recipient: Recipient) -> str:
        return self._delegate.address_of(recipient)

    def deliver(self, address: str, subject: str, body: str) -> bool:
        with self._lock:
            self._messages += 1
        return self._delegate.deliver(address, subject, body)


def one_shared_channel() -> None:
    """Three notifications share one channel object, and one connection."""
    heading("Variation 2 - one implementor, shared")

    section("three notifications, one channel object")
    log = TransportLog()
    pooled = PooledChannel(EmailChannel(Transports(log)))
    akin = Recipient.of("Akin", ChannelKind.EMAIL)

    notifications: list[Notification] = [
        SimpleNotification(pooled.acquire()),
        UrgentNotification(pooled.acquire()),
        DigestNotification(pooled.acquire())]
    for notification in notifications:
        notification.notify(akin, short_message())

    print(f"  abstractions sharing the channel : {pooled.users}")
    print(f"  messages through the one channel : {pooled.messages_sent}")
    print(f"  transport connections opened     : {log.connections_opened}")

    print("""
A channel is expensive - an SMTP connection, an HTTP client, a vendor
session - and nothing in the pattern says each abstraction needs its
own. The sharing is invisible to whoever holds the notification, which
is GoF consequence 3 (hiding implementation details from clients).

What it costs: the implementor now holds shared state. It has to be
thread-safe, its failures belong to everybody using it at once, and it
cannot hold anything specific to one abstraction.""")
