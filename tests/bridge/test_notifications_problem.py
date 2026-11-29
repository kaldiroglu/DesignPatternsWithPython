"""The three notification designs without the pattern.

All three work, and every test of that passes. A solution is worth arguing for only if
the other designs had a fair test. What these tests then measure is the cost.
"""

import inspect
from types import ModuleType
from typing import get_protocol_members

import pytest
from printed import by, tidy_code_of

from dev.kaldiroglu.bridge.notifications import classic, class_per_pair, inherited_channel
from dev.kaldiroglu.bridge.notifications import switching
from dev.kaldiroglu.bridge.notifications.class_per_pair import (
    DigestEmailNotification,
    UrgentEmailNotification,
    UrgentSmsNotification,
)
from dev.kaldiroglu.bridge.notifications.classic import Notification, NotificationChannel
from dev.kaldiroglu.bridge.notifications.domain import (
    ChannelKind,
    Message,
    Recipient,
    TransportLog,
    Transports,
)
from dev.kaldiroglu.bridge.notifications.inherited_channel import (
    EmailBoundUrgentNotification,
    EmailSender,
)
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


def defined_in(module: ModuleType) -> list[type]:
    """The classes a module defines, not the ones it imports."""
    return [value for value in vars(module).values()
            if isinstance(value, type) and value.__module__ == module.__name__]


def axes() -> tuple[int, int]:
    """The two axes, counted from the Bridge module: the concrete notification kinds and
    the concrete channels."""
    classes = defined_in(classic)
    kinds = [each for each in classes
             if issubclass(each, Notification) and not inspect.isabstract(each)]
    members = get_protocol_members(NotificationChannel)
    channels = [each for each in classes if each is not NotificationChannel
                and all(hasattr(each, member) for member in members)]
    return len(kinds), len(channels)


# Design 1: a match on each axis


def test_switching_works(log: TransportLog, transports: Transports) -> None:
    """switch: it works, over every channel"""
    notifier = SwitchingNotifier(transports)

    assert notifier.send(Kind.SIMPLE, ChannelKind.EMAIL, AKIN, SHORT).delivered
    assert notifier.send(Kind.URGENT, ChannelKind.SMS, AKIN, SHORT).delivered
    assert notifier.send(Kind.SIMPLE, ChannelKind.PUSH, AKIN, SHORT).delivered
    assert len(log) == 3


def test_the_forgotten_rule(transports: Transports) -> None:
    """switch: three branches send an SMS and two state the rule, so one forgot"""
    notifier = SwitchingNotifier(transports)

    assert notifier.send(Kind.SIMPLE, ChannelKind.SMS, AKIN, LONG).delivered
    with pytest.raises(ValueError, match="SMS over 160 characters"):
        notifier.send(Kind.DIGEST, ChannelKind.SMS, AKIN, LONG)


def test_branches_multiply() -> None:
    """switch: nine branches by hand, and the SMS rule written in two of three; counted
    from the class's code"""
    code = tidy_code_of(SwitchingNotifier)

    assert code.count("case ") == 12
    leaves = sum(code.count(f"case ChannelKind.{kind.name}:") for kind in ChannelKind)
    assert leaves == 9 == len(Kind) * len(ChannelKind)

    assert code.count("case ChannelKind.SMS:") == 3
    assert code.count("Transports.SMS_LIMIT") == 2
    assert code.count("case ChannelKind.PUSH:") == 3
    assert code.count("Transports.PUSH_LIMIT") == 3


# Design 2: a class per (kind, channel) pair


def test_class_per_pair_works(log: TransportLog, transports: Transports) -> None:
    """class per pair: it works, and the retry is written once per channel"""
    on_email = UrgentEmailNotification(transports).send(AKIN, SHORT)
    on_sms = UrgentSmsNotification(transports).send(AKIN, SHORT)

    assert on_email.delivered and on_sms.delivered
    assert (on_email.channel, on_sms.channel) == ("email", "sms")
    assert len(log) == 2


def test_both_copies_retry(log: TransportLog, transports: Transports) -> None:
    """class per pair: a retried failure costs two sends, in both copies"""
    log.fail_next(1)
    assert UrgentEmailNotification(transports).send(AKIN, SHORT).attempts == 2

    log.fail_next(1)
    assert UrgentSmsNotification(transports).send(AKIN, SHORT).attempts == 2


def test_classes_multiply() -> None:
    """class per pair: the class count is the product of the two axes, which are counted
    from the Bridge module and match the two enums the runs count"""
    kinds, channels = axes()

    assert (kinds, channels) == (3, 3) == (len(Kind), len(ChannelKind))
    assert kinds * channels == 9
    assert kinds * (channels + 1) == 12
    assert (kinds + 1) * channels == 12
    assert kinds + channels == 6


def test_inheritance_adds_a_base_class_per_channel() -> None:
    """inherit the channel: a base class per channel plus a class per pair, twelve against
    nine"""
    kinds, channels = axes()

    assert EmailBoundUrgentNotification.__bases__ == (EmailSender,)
    assert kinds * channels == 9
    assert channels + kinds * channels == 12


# Design 3: the notification inherits the channel


def test_inheritance_ignores_the_preference(transports: Transports) -> None:
    """inherit the channel: it works, and it ignores what the user asked for"""
    prefers_sms = Recipient.of("Bora", ChannelKind.SMS)
    result = EmailBoundUrgentNotification(transports).send(prefers_sms, SHORT)

    assert result.delivered
    assert prefers_sms.preferred is ChannelKind.SMS
    assert result.channel == "email"
    assert result.channel != prefers_sms.preferred.name.lower()


def test_the_channel_is_the_type(transports: Transports) -> None:
    """inherit the channel: the channel is the base class, and the object holds no channel
    that could be changed"""
    urgent = EmailBoundUrgentNotification(transports)

    assert issubclass(EmailBoundUrgentNotification, EmailSender)
    assert not hasattr(urgent, "channel")
    assert all(not isinstance(value, NotificationChannel) for value in vars(urgent).values())


def test_all_three_designs_work(log: TransportLog, transports: Transports) -> None:
    """all three designs put the same messages on the wire"""
    UrgentEmailNotification(transports).send(AKIN, SHORT)
    DigestEmailNotification(transports).send(AKIN, SHORT)
    EmailBoundUrgentNotification(transports).send(AKIN, SHORT)
    SwitchingNotifier(transports).send(Kind.SIMPLE, ChannelKind.EMAIL, AKIN, SHORT)

    assert log.count("email") == 4


# What the runs print


def test_stage_one_run() -> None:
    assert by(switching.stage_one) == [
        "=" * 72,
        "Two axes, and three designs that tie them together",
        "=" * 72,
        "",
        "--- 1. one class, a switch on each axis ---------------------------------",
        "  works: 2 messages on the wire",
        "  but 3 kinds x 3 channels = 9 branches, in one method",
    ]


def test_forgotten_rule_run() -> None:
    assert by(switching.forgotten_rule) == [
        "",
        "--- 1. one class, a switch on each axis ---------------------------------",
        "",
        "  the 160-character rule is stated in two of the three SMS branches, so:",
        "  ValueError: SMS over 160 characters",
        "  nobody removed the rule from _send_digest - it was never added",
    ]


def test_stage_two_run() -> None:
    assert by(class_per_pair.stage_two) == [
        "",
        "--- 2. a class for every (kind, channel) pair ---------------------------",
        "  works: 2 messages, 2 classes",
        "The retry loop - the only thing 'urgent' means - is written twice, in",
        "two classes that cannot share it, and will be written a third time",
        "when push arrives.",
        "",
        "3 kinds x 3 channels = 9 classes",
        "a fourth channel     = 3 more",
        "a fourth kind        = 3 more",
    ]


def test_stage_three_run() -> None:
    assert by(inherited_channel.stage_three) == [
        "",
        "--- 3. the notification inherits the channel ----------------------------",
        "  Bora's stored preference : SMS",
        "  the notification used    : email",
        "  delivered                : True",
        "",
        "Nothing failed. Bora simply did not get what he asked for, and the",
        "result says the send succeeded.",
        "",
        "EmailBoundUrgentNotification is an EmailSender - not 'has a channel'",
        "but is one - so a preference read from a database at run time cannot",
        "reach it. A superclass is chosen when the code is compiled.",
    ]
