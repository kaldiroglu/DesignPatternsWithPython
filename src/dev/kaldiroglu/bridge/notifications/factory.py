"""A variation: a factory chooses the channel, so the caller never names one.

GoF implementation issue 2 (creating the right Implementor object) asks: "How, when, and
where do you decide which Implementor class to instantiate when there's more than one?" In
`classic` the caller decides, by writing `SmsChannel(transports)`. Then every caller knows
every channel class, and the choice is made where the notification is created, not where
the knowledge is.

Here the choice is in one place. A channel factory is any callable that takes a recipient
and returns a channel; `PreferenceChannelFactory` reads the recipient's stored
preference. `NotificationService` joins a kind and a channel, in one line, while the
program runs.
"""

from collections.abc import Callable
from typing import Self

from dev.kaldiroglu.bridge.notifications.classic import (
    EmailChannel,
    Notification,
    NotificationChannel,
    PushChannel,
    SimpleNotification,
    SmsChannel,
    UrgentNotification,
)
from dev.kaldiroglu.bridge.notifications.domain import (
    ChannelKind,
    DeliveryResult,
    Message,
    Recipient,
    TransportLog,
    Transports,
    heading,
    section,
    short_message,
)

type ChannelFactory = Callable[[Recipient], NotificationChannel]
"""Returns the channel a recipient should be reached on, now."""


class PreferenceChannelFactory:
    """Chooses the channel from what the user asked for, a value from a database that is
    known only while the program runs.

    With the channel as a base class, this method cannot exist: a base class cannot be
    chosen while the program runs. The channels are made once and shared, the simplest
    form of GoF implementation issue 3 (sharing implementors); `shared` shows what that
    costs.
    """

    def __init__(self, transports: Transports) -> None:
        self._channels: dict[ChannelKind, NotificationChannel] = {
            ChannelKind.EMAIL: EmailChannel(transports),
            ChannelKind.SMS: SmsChannel(transports),
            ChannelKind.PUSH: PushChannel(transports),
        }

    def __call__(self, recipient: Recipient) -> NotificationChannel:
        return self._channels[recipient.preferred]

    def register(self, kind: ChannelKind, channel: NotificationChannel) -> Self:
        """Registering a channel is one line, and no notification kind changes."""
        self._channels[kind] = channel
        return self


class NotificationService:
    """What the application calls. It holds no channel name, no `match`, and nothing about
    who prefers what. The two axes meet here, in one line, while the program runs."""

    def __init__(self, factory: ChannelFactory) -> None:
        self._factory = factory

    def send(self, kind: Callable[[NotificationChannel], Notification], to: Recipient,
             message: Message) -> DeliveryResult:
        """`kind` builds the notification once the channel is known, for example
        `UrgentNotification`."""
        return kind(self._factory(to)).notify(to, message)


def preference() -> None:
    """A factory decides which channel each recipient gets."""
    heading("Variation 1 - the factory chooses the implementor")
    section("each recipient is reached the way they asked to be")
    service = NotificationService(PreferenceChannelFactory(Transports(TransportLog())))

    people = [Recipient.of("Akin", ChannelKind.EMAIL),
              Recipient.of("Bora", ChannelKind.SMS),
              Recipient.of("Ceyda", ChannelKind.PUSH)]
    for person in people:
        result = service.send(UrgentNotification, person, short_message())
        print(f"  {person.name:<6} prefers {person.preferred.name:<5} "
              f"-> sent over {result.channel}")

    print("""
One notification kind, one call site, three channels - chosen from a
value that came out of a database while the program was running.

This is the demo that cannot be written at all against the design in
the problem package, where Bora was sent an email.""")


def kind_and_channel() -> None:
    """The kind and the channel are chosen separately."""
    section("the kind and the channel are chosen separately")
    service = NotificationService(PreferenceChannelFactory(Transports(TransportLog())))
    bora = Recipient.of("Bora", ChannelKind.SMS)

    print(f"  simple -> {service.send(SimpleNotification, bora, short_message()).channel}")
    print(f"  urgent -> {service.send(UrgentNotification, bora, short_message()).channel}")
    print("  the caller named neither a channel class nor a combination class")


def re_route() -> None:
    """When a vendor goes down, one line of configuration moves its traffic."""
    section("when a vendor goes down")
    transports = Transports(TransportLog())
    factory = PreferenceChannelFactory(transports)

    factory.register(ChannelKind.PUSH, EmailChannel(transports))
    service = NotificationService(factory)

    result = service.send(UrgentNotification, Recipient.of("Ceyda", ChannelKind.PUSH),
                          short_message())

    print(f"  Ceyda prefers PUSH, push is re-pointed at email -> {result.channel}")
    print("  one line of configuration, and no notification kind was touched")
