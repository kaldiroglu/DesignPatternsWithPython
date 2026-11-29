"""The Bridge: a notification holds a channel instead of being one.

Two hierarchies and one reference between them. `Notification` and its three subclasses
say what is sent; `NotificationChannel` and its three classes say how it goes out. Three
kinds and three channels are six classes, and they make all nine pairs.

The channel answers questions about itself: `address_of`, `max_body_length`,
`supports_subject`, and `deliver`. The notification builds its work from those answers,
and never asks which channel it holds.
"""

from abc import ABC, abstractmethod
from typing import Protocol, Self, final, runtime_checkable

from dev.kaldiroglu.bridge.notifications.domain import (
    ChannelKind,
    DeliveryResult,
    Message,
    Recipient,
    TransportLog,
    Transports,
    heading,
    long_message,
    section,
    short_message,
)


@runtime_checkable
class NotificationChannel(Protocol):
    """The Implementor: what every delivery channel can do, as primitive operations.

    Every member is a question about the channel, and none is about notifications. There is
    no `send_urgent` and no `send_digest`: those belong to the abstraction. GoF
    Participants (p. 154): "Typically the Implementor interface provides only primitive
    operations, and Abstraction defines higher-level operations based on these
    primitives."
    """

    @property
    def name(self) -> str:
        """What this channel is called in logs and results."""
        ...

    @property
    def max_body_length(self) -> int:
        """The longest body this channel carries. The abstraction asks; it never assumes."""
        ...

    @property
    def supports_subject(self) -> bool:
        """Whether the channel carries a subject line, or only one piece of text."""
        ...

    def address_of(self, recipient: Recipient) -> str:
        """How this channel finds a person: an email address, a phone number, a token."""
        ...

    def deliver(self, address: str, subject: str, body: str) -> bool:
        """Hands one message to the channel. Returns `False` if it could not deliver it."""
        ...


class EmailChannel:
    """A ConcreteImplementor. It knows one vendor service and nothing about urgent or
    digest notifications."""

    name = "email"
    max_body_length = Transports.EMAIL_LIMIT
    supports_subject = True

    def __init__(self, transports: Transports) -> None:
        self._transports = transports
        self._connected = False

    def address_of(self, recipient: Recipient) -> str:
        return recipient.email

    def deliver(self, address: str, subject: str, body: str) -> bool:
        if not self._connected:
            self._transports.open_connection()
            self._connected = True
        return self._transports.smtp_send(address, subject, body)


class SmsChannel:
    """A ConcreteImplementor whose vendor has rules: 160 characters and no subject line.

    The rules are answered here, once, and then hold for every kind of notification. In
    `switching`, three branches send an SMS; two of them state the rule, and one forgot
    it.
    """

    name = "sms"
    max_body_length = Transports.SMS_LIMIT
    supports_subject = False

    def __init__(self, transports: Transports) -> None:
        self._transports = transports
        self._connected = False

    def address_of(self, recipient: Recipient) -> str:
        return recipient.phone

    def deliver(self, address: str, subject: str, body: str) -> bool:
        if not self._connected:
            self._transports.open_connection()
            self._connected = True
        return self._transports.sms_submit(address, body)


class PushChannel:
    """A third ConcreteImplementor. Adding it cost one class and changed nothing else."""

    name = "push"
    max_body_length = Transports.PUSH_LIMIT
    supports_subject = False

    def __init__(self, transports: Transports) -> None:
        self._transports = transports
        self._connected = False

    def address_of(self, recipient: Recipient) -> str:
        return recipient.device_token

    def deliver(self, address: str, subject: str, body: str) -> bool:
        if not self._connected:
            self._transports.open_connection()
            self._connected = True
        return self._transports.push_notify(address, body)


class Notification(ABC):
    """The Abstraction: what a notification is, to the rest of the application.

    It holds a channel in a public attribute, and the attribute can be given a different
    channel at any time: `notification.channel = SmsChannel(transports)`. Nothing in the
    designs without the pattern can do that, because there the channel is the class.

    `_dispatch` is written only in the channel's primitive operations. It asks for the
    address, the length limit and whether there is a subject line. It never asks which
    channel it holds.
    """

    def __init__(self, channel: NotificationChannel) -> None:
        self.channel = channel

    @abstractmethod
    def notify(self, to: Recipient, message: Message) -> DeliveryResult:
        """What this kind of notification does. The subclasses define it."""

    @final
    def _dispatch(self, to: Recipient, message: Message, attempts: int) -> DeliveryResult:
        """Hands one message to the channel in use, shaped to fit it. Every subclass is
        written on this method, and it is why the SMS length rule is stated once."""
        address = self.channel.address_of(to)
        body = (message.body if self.channel.supports_subject
                else f"{message.subject}: {message.body}")
        body = self._fit(body)
        delivered = self.channel.deliver(address, message.subject, body)
        return DeliveryResult(delivered, self.channel.name, address, body, attempts)

    @final
    def _fit(self, body: str) -> str:
        """Cuts a body to what the channel in use carries."""
        return body[:self.channel.max_body_length]


class SimpleNotification(Notification):
    """A RefinedAbstraction: say it once, over the channel in use."""

    def notify(self, to: Recipient, message: Message) -> DeliveryResult:
        return self._dispatch(to, message, 1)


class UrgentNotification(Notification):
    """A RefinedAbstraction: mark it urgent, and try again if the channel refuses it.

    The retry is written here, once, so it holds over every channel, including channels
    added later. `class_per_pair` needed one copy of it for each channel.
    """

    def __init__(self, channel: NotificationChannel, max_attempts: int = 2) -> None:
        super().__init__(channel)
        self.max_attempts = max_attempts

    def notify(self, to: Recipient, message: Message) -> DeliveryResult:
        marked = Message(f"URGENT {message.subject}", message.body)
        result = self._dispatch(to, marked, 1)
        for attempt in range(2, self.max_attempts + 1):
            if result.delivered:
                break
            result = self._dispatch(to, marked, attempt)
        return result


class DigestNotification(Notification):
    """A RefinedAbstraction with its own data: it collects messages, then sends one.

    It has its own state and its own steps, and still says nothing about any channel.
    `len(digest)` is the number of messages waiting.
    """

    def __init__(self, channel: NotificationChannel) -> None:
        super().__init__(channel)
        self._pending: list[Message] = []

    def __len__(self) -> int:
        return len(self._pending)

    def add(self, message: Message) -> Self:
        """Adds a message to the digest. Nothing is sent yet."""
        self._pending.append(message)
        return self

    def notify(self, to: Recipient, message: Message) -> DeliveryResult:
        self.add(message)
        return self.flush(to)

    def flush(self, to: Recipient) -> DeliveryResult:
        """Sends everything collected so far as one message."""
        body = " | ".join(message.body for message in self._pending)
        combined = Message(f"Your digest ({len(self._pending)})", body)
        # _fit is inherited: whatever the channel's limit is, the digest keeps to it.
        result = self._dispatch(to, combined, 1)
        if result.delivered:
            self._pending.clear()  # a failed send keeps the messages for the next flush
        return result


def combinations() -> None:
    """Three notification kinds over three channels, from six classes."""
    heading("The Bridge - two hierarchies, one reference")
    kinds = [SimpleNotification, UrgentNotification, DigestNotification]
    log = TransportLog()
    transports = Transports(log)
    channels: list[NotificationChannel] = [
        EmailChannel(transports), SmsChannel(transports), PushChannel(transports)]
    section(f"{len(kinds)} kinds x {len(channels)} channels, "
            f"from {len(kinds)} + {len(channels)} classes")
    akin = Recipient.of("Akin", ChannelKind.EMAIL)

    for channel in channels:
        simple = SimpleNotification(channel).notify(akin, short_message())
        urgent = UrgentNotification(channel).notify(akin, short_message())
        digest = DigestNotification(channel).add(short_message()).notify(akin, short_message())
        print(f"  {channel.name:<6} simple={simple.delivered} urgent={urgent.delivered} "
              f"digest={digest.delivered}")

    print(f"  {len(log)} messages, and every combination worked")
    print()
    print(f"Notification + {len(kinds)} refinements, "
          f"NotificationChannel + {len(channels)} implementations.")
    print("A fourth channel costs one class and no notification kind is touched;")
    print("a fourth kind costs one class and no channel is touched.")


def channel_rules() -> None:
    """One long message, one UrgentNotification class: each channel sets the length."""
    section("the channel's rules are asked for, never assumed")
    transports = Transports(TransportLog())
    akin = Recipient.of("Akin", ChannelKind.EMAIL)
    message = long_message()

    on_email = UrgentNotification(EmailChannel(transports)).notify(akin, message)
    on_sms = UrgentNotification(SmsChannel(transports)).notify(akin, message)
    on_push = UrgentNotification(PushChannel(transports)).notify(akin, message)

    print("  one UrgentNotification class, one long message:")
    print(f"    over email : {len(on_email.body_sent)} characters")
    print(f"    over sms   : {len(on_sms.body_sent)} characters  "
          f"(truncated: {on_sms.truncated(message.body)})")
    print(f"    over push  : {len(on_push.body_sent)} characters")
    print("""
The notification asked max_body_length. It never asked which channel
it was holding - and there is no isinstance anywhere in this module.

The digest gets the same treatment for free, which is why the bug that
threw in the problem package cannot happen here.""")


def swap() -> None:
    """The channel changes on a notification that already exists."""
    section("the channel can change on a notification that already exists")
    log = TransportLog()
    transports = Transports(log)
    akin = Recipient.of("Akin", ChannelKind.EMAIL)

    notification = UrgentNotification(EmailChannel(transports))
    print(f"  channel            : {notification.channel.name}")
    notification.notify(akin, short_message())

    notification.channel = SmsChannel(transports)
    print(f"  after channel =    : {notification.channel.name}   (the same object)")
    notification.notify(akin, short_message())

    print(f"  on the wire        : {log.count('email')} email, {log.count('sms')} sms")
