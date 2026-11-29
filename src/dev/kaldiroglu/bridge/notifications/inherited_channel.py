"""The third design without the pattern: the notification inherits the channel.

`EmailSender` is a base class that is the email channel: the SMTP details are in one
place, and a subclass gets them. That is a fair idea. What it also decides is that every
subclass is an email, for as long as the class exists.

Problem: `EmailBoundUrgentNotification` is an `EmailSender`; it does not have a channel,
it is one. Its base class was fixed when the class was written, so a user who prefers SMS
cannot be served by this object, and the result still says "delivered". The retry is
inside an email class, so the SMS version must copy it, and a second channel is a new
class for every kind. GoF Motivation drawback 2 (p. 152): "It makes client code
platform-dependent."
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


class EmailSender:
    """A base class that is the email channel."""

    def __init__(self, transports: Transports) -> None:
        self._transports = transports

    def _deliver(self, address: str, subject: str, body: str) -> bool:
        return self._transports.smtp_send(address, subject, body)

    @property
    def _channel_name(self) -> str:
        return "email"


class EmailBoundUrgentNotification(EmailSender):
    """An urgent notification that is an email sender."""

    def send(self, to: Recipient, m: Message) -> DeliveryResult:
        ok = self._deliver(to.email, m.subject, m.body)
        attempts = 1
        if not ok:
            ok = self._deliver(to.email, m.subject, m.body)
            attempts = 2
        return DeliveryResult(ok, self._channel_name, to.email, m.body, attempts)


def stage_three() -> None:
    """Stage three: the notification inherits the channel; Bora's preference is lost."""
    section("3. the notification inherits the channel")
    urgent = EmailBoundUrgentNotification(Transports(TransportLog()))
    bora = Recipient.of("Bora", ChannelKind.SMS)

    result = urgent.send(bora, short_message())

    print(f"  Bora's stored preference : {bora.preferred.name}")
    print(f"  the notification used    : {result.channel}")
    print(f"  delivered                : {result.delivered}")
    print("""
Nothing failed. Bora simply did not get what he asked for, and the
result says the send succeeded.

EmailBoundUrgentNotification is an EmailSender - not 'has a channel'
but is one - so a preference read from a database at run time cannot
reach it. A superclass is chosen when the code is compiled.""")
