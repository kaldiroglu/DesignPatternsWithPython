"""What every design in this example shares: the values, the three vendor services, and the
log that records every send.

Every design, with or without the pattern, ends at the same three vendor calls in
`Transports`, and `TransportLog` records each one. So the designs do the same work on the
same services, and each claim about them is a count. Failures are planned with
`TransportLog.fail_next(n)`, never random, so every run prints the same lines.
"""

import enum
from dataclasses import dataclass


class ChannelKind(enum.Enum):
    """The delivery channels the company has contracts for."""

    EMAIL = enum.auto()
    SMS = enum.auto()
    PUSH = enum.auto()


@dataclass(frozen=True)
class Message:
    """What we want to say. Nothing here knows how it will be delivered."""

    subject: str
    body: str


@dataclass(frozen=True)
class Recipient:
    """Somebody we need to reach, and the ways we are allowed to reach them.

    `preferred` is chosen by the user and stored in a database, so the program knows it
    only while it runs.
    """

    name: str
    email: str
    phone: str
    device_token: str
    preferred: ChannelKind

    @classmethod
    def of(cls, name: str, preferred: ChannelKind) -> "Recipient":
        handle = name.lower()
        return cls(name, f"{handle}@example.com", "+90-555-0100", f"device-{handle}",
                   preferred)


@dataclass(frozen=True)
class DeliveryResult:
    """What happened when we tried to reach somebody."""

    delivered: bool
    channel: str
    address: str
    body_sent: str
    attempts: int

    def truncated(self, original_body: str) -> bool:
        return len(self.body_sent) < len(original_body)


@dataclass(frozen=True)
class Sent:
    """One raw send, as the vendor service saw it."""

    channel: str
    address: str
    body: str


class TransportLog:
    """Every raw send that any design makes, so that all the designs are measured the same
    way. `len(log)` is the number of sends.
    """

    def __init__(self) -> None:
        self._sends: list[Sent] = []
        self._failures_due = 0
        self.connections_opened = 0
        """How many times a channel opened a connection to its vendor."""

    def fail_next(self, count: int) -> None:
        """The next `count` sends fail."""
        self._failures_due += count

    def record(self, channel: str, address: str, body: str) -> bool:
        """Records one send. Returns `False` when a planned failure is due."""
        self._sends.append(Sent(channel, address, body))
        if self._failures_due:
            self._failures_due -= 1
            return False
        return True

    @property
    def sends(self) -> tuple[Sent, ...]:
        return tuple(self._sends)

    def __len__(self) -> int:
        return len(self._sends)

    def count(self, channel: str) -> int:
        """How many sends went out over `channel`."""
        return sum(sent.channel == channel for sent in self._sends)


class Transports:
    """The three vendor services, as they were given to us. Nobody gets to redesign them.

    Each one has its own name for "send", its own idea of an address and its own limits.
    """

    SMS_LIMIT = 160
    """An SMS is 160 characters."""

    PUSH_LIMIT = 120
    """The platform limits a push payload."""

    EMAIL_LIMIT = 10_000
    """Mail servers take far more than we will ever send."""

    def __init__(self, log: TransportLog) -> None:
        self._log = log

    def open_connection(self) -> None:
        """Opens one connection to a vendor. A channel does this once, before its first
        send."""
        self._log.connections_opened += 1

    def smtp_send(self, email_address: str, subject: str, body: str) -> bool:
        """The mail vendor: a subject and a body, to an address."""
        return self._log.record("email", email_address, body)

    def sms_submit(self, phone_number: str, text: str) -> bool:
        """The SMS vendor: one string, to a number. No subject, and at most 160
        characters."""
        if len(text) > self.SMS_LIMIT:
            raise ValueError(f"SMS over {self.SMS_LIMIT} characters")
        return self._log.record("sms", phone_number, text)

    def push_notify(self, device_token: str, payload: str) -> bool:
        """The push vendor: a payload, to a device token."""
        if len(payload) > self.PUSH_LIMIT:
            raise ValueError(f"push payload over {self.PUSH_LIMIT}")
        return self._log.record("push", device_token, payload)


def heading(title: str) -> None:
    print("=" * 72)
    print(title)
    print("=" * 72)


def section(title: str) -> None:
    print(f"\n--- {title} {'-' * max(0, 68 - len(title))}")


def short_message() -> Message:
    """The message most runs send, so that their output can be compared."""
    return Message("Order 4021 shipped", "It is on its way.")


def long_message() -> Message:
    """Long enough that the channels handle it in different ways."""
    return Message(
        "Payment failed",
        "We could not take payment for order 4021. Please update the card on file. "
        "If the payment is not completed within 48 hours the order will be released "
        "and the reserved stock returned to the warehouse for other customers.")
