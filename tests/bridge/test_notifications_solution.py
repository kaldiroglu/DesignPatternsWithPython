"""The notification Bridge, its two variations, and a comparison with the designs without
the pattern.

Most tests here check one thing: a notification kind is tested once, and then holds over
every channel, including channels written after it.
"""

import inspect
from collections.abc import Callable
from types import ModuleType
from typing import get_protocol_members

import pytest
from printed import by, tidy_code_of

from dev.kaldiroglu.bridge.notifications import classic, factory, shared
from dev.kaldiroglu.bridge.notifications.class_per_pair import UrgentEmailNotification
from dev.kaldiroglu.bridge.notifications.classic import (
    DigestNotification,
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
    Sent,
    TransportLog,
    Transports,
)
from dev.kaldiroglu.bridge.notifications.factory import (
    NotificationService,
    PreferenceChannelFactory,
)
from dev.kaldiroglu.bridge.notifications.shared import PooledChannel
from dev.kaldiroglu.bridge.notifications.switching import Kind, SwitchingNotifier

SHORT = Message("Order shipped", "It is on its way.")
LONG = Message(
    "Payment failed",
    "We could not take payment for order 4021. Please update the card on file. "
    "If the payment is not completed within 48 hours the order will be released "
    "and the reserved stock returned to the warehouse for other customers.")
AKIN = Recipient.of("Akin", ChannelKind.EMAIL)


@pytest.fixture
def log() -> TransportLog:
    return TransportLog()


@pytest.fixture
def transports(log: TransportLog) -> Transports:
    return Transports(log)


def all_channels(transports: Transports) -> list[NotificationChannel]:
    return [EmailChannel(transports), SmsChannel(transports), PushChannel(transports)]


class Fax:
    """A channel written in a test: it has the protocol's members and inherits nothing."""

    def __init__(self, name: str, max_body_length: int, supports_subject: bool) -> None:
        self.name = name
        self.max_body_length = max_body_length
        self.supports_subject = supports_subject

    def address_of(self, recipient: Recipient) -> str:
        return recipient.phone

    def deliver(self, address: str, subject: str, body: str) -> bool:
        return True


def defined_in(module: ModuleType) -> list[type]:
    """The classes a module defines, not the ones it imports."""
    return [value for value in vars(module).values()
            if isinstance(value, type) and value.__module__ == module.__name__]


# The classic Bridge


def test_every_kind_over_every_channel(log: TransportLog, transports: Transports) -> None:
    """every kind works over every channel: 3 x 3, from 3 + 3 classes"""
    for channel in all_channels(transports):
        assert SimpleNotification(channel).notify(AKIN, SHORT).delivered
        assert UrgentNotification(channel).notify(AKIN, SHORT).delivered
        assert DigestNotification(channel).add(SHORT).notify(AKIN, SHORT).delivered
    assert len(log) == 9


def test_the_retry_is_written_once(log: TransportLog, transports: Transports) -> None:
    """the retry is in one place and holds over every channel: two attempts on each of
    three channels is six sends"""
    for channel in all_channels(transports):
        log.fail_next(1)
        assert UrgentNotification(channel).notify(AKIN, SHORT).attempts == 2
    assert len(log) == 6


def test_the_abstraction_asks_for_limits(transports: Transports) -> None:
    """the channel's limit is asked for, not assumed, and every kind keeps to it"""
    on_email = UrgentNotification(EmailChannel(transports)).notify(AKIN, LONG)
    on_sms = UrgentNotification(SmsChannel(transports)).notify(AKIN, LONG)
    on_push = UrgentNotification(PushChannel(transports)).notify(AKIN, LONG)

    assert not on_email.truncated(LONG.body)
    assert len(on_sms.body_sent) == Transports.SMS_LIMIT
    assert len(on_push.body_sent) == Transports.PUSH_LIMIT

    # The digest, which forgot the rule in `switching`, keeps it here.
    digest = DigestNotification(SmsChannel(transports)).add(LONG).add(LONG).notify(AKIN, LONG)
    assert digest.delivered
    assert len(digest.body_sent) == Transports.SMS_LIMIT


def test_a_channel_without_a_subject_line(transports: Transports) -> None:
    """a channel without a subject line gets the subject folded into the body"""
    on_sms = SimpleNotification(SmsChannel(transports)).notify(AKIN, SHORT)

    assert on_sms.body_sent.startswith("Order shipped: ")


def test_the_channel_is_chosen_at_run_time(log: TransportLog, transports: Transports) -> None:
    """the channel can change on a notification that already exists"""
    notification = UrgentNotification(EmailChannel(transports))
    assert notification.channel.name == "email"
    notification.notify(AKIN, SHORT)

    notification.channel = SmsChannel(transports)

    assert notification.channel.name == "sms"
    notification.notify(AKIN, SHORT)
    assert (log.count("email"), log.count("sms")) == (1, 1)


def test_a_refinement_may_hold_state(log: TransportLog, transports: Transports) -> None:
    """a refined abstraction may hold state and still know nothing about channels"""
    digest = DigestNotification(EmailChannel(transports))
    digest.add(Message("A", "first")).add(Message("B", "second"))
    assert len(digest) == 2
    assert len(log) == 0

    result = digest.flush(AKIN)
    assert len(log) == 1
    assert "first" in result.body_sent and "second" in result.body_sent
    assert len(digest) == 0


def test_a_failed_flush_keeps_the_messages(log: TransportLog, transports: Transports) -> None:
    """a digest that fails to send keeps its messages for the next flush"""
    digest = DigestNotification(EmailChannel(transports))
    digest.add(Message("A", "first")).add(Message("B", "second"))
    log.fail_next(1)

    assert not digest.flush(AKIN).delivered
    assert len(digest) == 2

    second = digest.flush(AKIN)
    assert second.delivered
    assert "first" in second.body_sent and "second" in second.body_sent
    assert len(digest) == 0


def test_a_new_channel_costs_one_class() -> None:
    """a new channel costs one class, inherits nothing, and works with every kind at once"""
    fax = Fax("fax", 2000, True)

    assert isinstance(fax, NotificationChannel)
    assert SimpleNotification(fax).notify(AKIN, SHORT).delivered
    assert UrgentNotification(fax).notify(AKIN, SHORT).delivered
    assert DigestNotification(fax).add(SHORT).notify(AKIN, SHORT).delivered


def test_a_new_kind_costs_one_class(log: TransportLog, transports: Transports) -> None:
    """a new kind costs one class and works over every channel at once"""

    class QuietNotification(Notification):
        """Never retries, and cuts the body hard. Written once."""

        def notify(self, to: Recipient, message: Message) -> DeliveryResult:
            return self._dispatch(to, Message(message.subject, self._fit(message.body)), 1)

    for channel in all_channels(transports):
        assert QuietNotification(channel).notify(AKIN, LONG).delivered
    assert len(log) == 3


def test_the_arithmetic() -> None:
    """kinds + channels, counted from the module itself"""
    classes = defined_in(classic)
    kinds = [each for each in classes
             if issubclass(each, Notification) and not inspect.isabstract(each)]
    members = get_protocol_members(NotificationChannel)
    channels = [each for each in classes if each is not NotificationChannel
                and all(hasattr(each, member) for member in members)]

    assert len(kinds) == 3
    assert len(channels) == 3
    assert len(kinds) + len(channels) == 6
    assert len(kinds) * len(channels) == 9
    assert Notification in classes and NotificationChannel in classes
    assert len(kinds) + len(channels) + 2 == 8


def test_a_notification_needs_a_channel() -> None:
    """a notification needs a channel: the parameter has no default"""
    channel = inspect.signature(SimpleNotification).parameters["channel"]

    assert channel.default is inspect.Parameter.empty
    with pytest.raises(TypeError):
        SimpleNotification()  # type: ignore[call-arg]


def test_the_bridge_module_never_tests_a_type() -> None:
    """the channel_rules run says there is no isinstance in the module: its code calls it
    nowhere (the printed sentence names it, without a call)"""
    assert "isinstance(" not in tidy_code_of("dev/kaldiroglu/bridge/notifications/classic.py")


# Variation 1: a factory chooses


def test_the_factory_follows_the_preference(log: TransportLog, transports: Transports) -> None:
    """factory: each recipient is reached the way they asked to be"""
    service = NotificationService(PreferenceChannelFactory(transports))

    to_akin = service.send(UrgentNotification, Recipient.of("Akin", ChannelKind.EMAIL), SHORT)
    to_bora = service.send(UrgentNotification, Recipient.of("Bora", ChannelKind.SMS), SHORT)
    to_ceyda = service.send(UrgentNotification, Recipient.of("Ceyda", ChannelKind.PUSH), SHORT)

    assert (to_akin.channel, to_bora.channel, to_ceyda.channel) == ("email", "sms", "push")
    assert len(log) == 3


def test_kind_and_channel_are_independent(log: TransportLog, transports: Transports) -> None:
    """factory: the notification kind and the channel are chosen independently"""
    service = NotificationService(PreferenceChannelFactory(transports))
    bora = Recipient.of("Bora", ChannelKind.SMS)

    for kind in (SimpleNotification, UrgentNotification, DigestNotification):
        assert service.send(kind, bora, SHORT).channel == "sms"
    assert log.count("sms") == 3


def test_registering_a_channel(log: TransportLog, transports: Transports) -> None:
    """factory: pointing a kind at another channel touches no notification kind"""
    chooser = PreferenceChannelFactory(transports)
    chooser.register(ChannelKind.PUSH, EmailChannel(transports))
    service = NotificationService(chooser)

    result = service.send(UrgentNotification, Recipient.of("Ceyda", ChannelKind.PUSH), SHORT)

    assert result.channel == "email"
    assert log.count("push") == 0


# Variation 2: sharing a channel


def test_one_channel_many_notifications(log: TransportLog, transports: Transports) -> None:
    """shared: one channel object serves many notifications, over one connection"""
    pooled = PooledChannel(EmailChannel(transports))
    notifications: list[Notification] = [SimpleNotification(pooled.acquire()),
                                          UrgentNotification(pooled.acquire()),
                                          DigestNotification(pooled.acquire())]

    for notification in notifications:
        notification.notify(AKIN, SHORT)

    assert pooled.users == 3
    assert pooled.messages_sent == 3
    assert log.count("email") == 3
    assert log.connections_opened == 1


def test_own_channels_open_own_connections(log: TransportLog, transports: Transports) -> None:
    """not shared: three notifications with their own channels open three connections"""
    notifications: list[Notification] = [SimpleNotification(EmailChannel(transports)),
                                          UrgentNotification(EmailChannel(transports)),
                                          DigestNotification(EmailChannel(transports))]

    for notification in notifications:
        notification.notify(AKIN, SHORT)

    assert log.connections_opened == 3


def test_the_notifications_hold_the_same_object(transports: Transports) -> None:
    """shared: the notifications really hold the same channel object"""
    pooled = PooledChannel(EmailChannel(transports))
    a = SimpleNotification(pooled.acquire())
    b = UrgentNotification(pooled.acquire())

    assert a.channel is pooled
    assert b.channel is pooled
    assert pooled.users == 2


def test_pooling_changes_nothing_a_caller_sees(transports: Transports) -> None:
    """shared: a pooled channel behaves like the channel it wraps"""
    direct = UrgentNotification(EmailChannel(transports)).notify(AKIN, SHORT)
    via_pool = UrgentNotification(PooledChannel(EmailChannel(transports)).acquire()).notify(
        AKIN, SHORT)

    assert isinstance(PooledChannel(EmailChannel(transports)), NotificationChannel)
    assert (direct.channel, direct.body_sent) == (via_pool.channel, via_pool.body_sent)
    assert direct.delivered and via_pool.delivered


# The designs compared


def only_send(scenario: Callable[[Transports], object]) -> Sent:
    """Runs a scenario on a new log, checks it sent one message, and returns that send."""
    log = TransportLog()
    scenario(Transports(log))
    assert len(log) == 1
    return log.sends[0]


def test_the_designs_agree() -> None:
    """all three designs send the same urgent email"""
    by_switch = only_send(lambda t: SwitchingNotifier(t).send(
        Kind.URGENT, ChannelKind.EMAIL, AKIN, SHORT))
    by_pair_class = only_send(lambda t: UrgentEmailNotification(t).send(AKIN, SHORT))
    by_bridge = only_send(lambda t: UrgentNotification(EmailChannel(t)).notify(AKIN, SHORT))

    assert (by_switch.channel, by_switch.address) == (by_bridge.channel, by_bridge.address)
    assert (by_pair_class.channel, by_pair_class.body) == (by_bridge.channel, by_bridge.body)


def test_the_next_channel_is_one_class() -> None:
    """a fourth channel is one class, and every existing kind uses it"""
    whatsapp = Fax("whatsapp", 4096, False)

    for result in (SimpleNotification(whatsapp).notify(AKIN, SHORT),
                   UrgentNotification(whatsapp).notify(AKIN, SHORT),
                   DigestNotification(whatsapp).add(SHORT).notify(AKIN, SHORT)):
        assert result.delivered
        assert result.channel == "whatsapp"


# What the runs print


def test_combinations_run() -> None:
    assert by(classic.combinations) == [
        "=" * 72,
        "The Bridge - two hierarchies, one reference",
        "=" * 72,
        "",
        "--- 3 kinds x 3 channels, from 3 + 3 classes ----------------------------",
        "  email  simple=True urgent=True digest=True",
        "  sms    simple=True urgent=True digest=True",
        "  push   simple=True urgent=True digest=True",
        "  9 messages, and every combination worked",
        "",
        "Notification + 3 refinements, NotificationChannel + 3 implementations.",
        "A fourth channel costs one class and no notification kind is touched;",
        "a fourth kind costs one class and no channel is touched.",
    ]


def test_channel_rules_run() -> None:
    assert by(classic.channel_rules) == [
        "",
        "--- the channel's rules are asked for, never assumed --------------------",
        "  one UrgentNotification class, one long message:",
        "    over email : 218 characters",
        "    over sms   : 160 characters  (truncated: True)",
        "    over push  : 120 characters",
        "",
        "The notification asked max_body_length. It never asked which channel",
        "it was holding - and there is no isinstance anywhere in this module.",
        "",
        "The digest gets the same treatment for free, which is why the bug that",
        "threw in the problem package cannot happen here.",
    ]


def test_swap_run() -> None:
    assert by(classic.swap) == [
        "",
        "--- the channel can change on a notification that already exists --------",
        "  channel            : email",
        "  after channel =    : sms   (the same object)",
        "  on the wire        : 1 email, 1 sms",
    ]


def test_preference_run() -> None:
    assert by(factory.preference) == [
        "=" * 72,
        "Variation 1 - the factory chooses the implementor",
        "=" * 72,
        "",
        "--- each recipient is reached the way they asked to be ------------------",
        "  Akin   prefers EMAIL -> sent over email",
        "  Bora   prefers SMS   -> sent over sms",
        "  Ceyda  prefers PUSH  -> sent over push",
        "",
        "One notification kind, one call site, three channels - chosen from a",
        "value that came out of a database while the program was running.",
        "",
        "This is the demo that cannot be written at all against the design in",
        "the problem package, where Bora was sent an email.",
    ]


def test_kind_and_channel_run() -> None:
    assert by(factory.kind_and_channel) == [
        "",
        "--- the kind and the channel are chosen separately ----------------------",
        "  simple -> sms",
        "  urgent -> sms",
        "  the caller named neither a channel class nor a combination class",
    ]


def test_re_route_run() -> None:
    assert by(factory.re_route) == [
        "",
        "--- when a vendor goes down ---------------------------------------------",
        "  Ceyda prefers PUSH, push is re-pointed at email -> email",
        "  one line of configuration, and no notification kind was touched",
    ]


def test_shared_run() -> None:
    assert by(shared.one_shared_channel) == [
        "=" * 72,
        "Variation 2 - one implementor, shared",
        "=" * 72,
        "",
        "--- three notifications, one channel object -----------------------------",
        "  abstractions sharing the channel : 3",
        "  messages through the one channel : 3",
        "  transport connections opened     : 1",
        "",
        "A channel is expensive - an SMTP connection, an HTTP client, a vendor",
        "session - and nothing in the pattern says each abstraction needs its",
        "own. The sharing is invisible to whoever holds the notification, which",
        "is GoF consequence 3 (hiding implementation details from clients).",
        "",
        "What it costs: the implementor now holds shared state. It has to be",
        "thread-safe, its failures belong to everybody using it at once, and it",
        "cannot hold anything specific to one abstraction.",
    ]
