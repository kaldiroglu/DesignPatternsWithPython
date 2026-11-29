"""The second design without the pattern: one class for each (kind, channel) pair.

Each class is short and does one thing, so this is cleaner than the `match`. It is also the
design GoF draw in their first Motivation diagram, on p. 151, with the same fault.

Problem: the class name must name both axes, so the number of classes is the product of
the two. Three of the nine are written here. The retry, which is all that "urgent" means,
is written once in `UrgentEmailNotification` and again in `UrgentSmsNotification`, and
would be written a third time for push.
"""

from dev.kaldiroglu.bridge.notifications.domain import (
    ChannelKind,
    DeliveryResult,
    Message,
    Recipient,
    TransportLog,
    Transports,
    section,
    short_message,
)
from dev.kaldiroglu.bridge.notifications.switching import Kind


class UrgentEmailNotification:
    """An urgent notification, over email."""

    def __init__(self, transports: Transports) -> None:
        self._transports = transports

    def send(self, to: Recipient, m: Message) -> DeliveryResult:
        ok = self._transports.smtp_send(to.email, m.subject, m.body)
        attempts = 1
        if not ok:
            ok = self._transports.smtp_send(to.email, m.subject, m.body)
            attempts = 2
        return DeliveryResult(ok, "email", to.email, m.body, attempts)


class UrgentSmsNotification:
    """The same urgent notification, over SMS. Read it beside `UrgentEmailNotification`:
    the retry is the same, written a second time."""

    def __init__(self, transports: Transports) -> None:
        self._transports = transports

    def send(self, to: Recipient, m: Message) -> DeliveryResult:
        text = f"URGENT {m.subject}: {m.body}"[:Transports.SMS_LIMIT]
        ok = self._transports.sms_submit(to.phone, text)
        attempts = 1
        if not ok:
            ok = self._transports.sms_submit(to.phone, text)
            attempts = 2
        return DeliveryResult(ok, "sms", to.phone, text, attempts)


class DigestEmailNotification:
    """A third pair: a digest, over email."""

    def __init__(self, transports: Transports) -> None:
        self._transports = transports

    def send(self, to: Recipient, m: Message) -> DeliveryResult:
        combined = f"Digest: {m.body}"
        ok = self._transports.smtp_send(to.email, "Your digest", combined)
        return DeliveryResult(ok, "email", to.email, combined, 1)


def stage_two() -> None:
    """Stage two: a class for every (kind, channel) pair."""
    section("2. a class for every (kind, channel) pair")
    log = TransportLog()
    transports = Transports(log)
    akin = Recipient.of("Akin", ChannelKind.EMAIL)

    written: list[type[UrgentEmailNotification | UrgentSmsNotification]] = [
        UrgentEmailNotification, UrgentSmsNotification]
    for pair in written:
        pair(transports).send(akin, short_message())

    kinds, channels = len(Kind), len(ChannelKind)
    print(f"  works: {len(log)} messages, {len(written)} classes")
    print("The retry loop - the only thing 'urgent' means - is written twice, in")
    print("two classes that cannot share it, and will be written a third time")
    print("when push arrives.")
    print()
    print(f"{kinds} kinds x {channels} channels = {kinds * channels} classes")
    print(f"a fourth channel     = {kinds} more")
    print(f"a fourth kind        = {channels} more")
