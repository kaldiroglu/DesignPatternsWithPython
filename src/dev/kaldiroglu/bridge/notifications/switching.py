"""The first design without the pattern: one class, one method, and a `match` on each axis.

This is the code after the second channel arrives, before anybody has time to think. It
works, and for two kinds and two channels it is clear.

Problem: every branch is one (kind, channel) pair, written by hand: three kinds and three
channels are nine branches in one class. Adding a channel means editing every kind's
branch, and adding a kind means editing every channel's branch. The SMS length rule
belongs to nothing, so it is repeated wherever somebody remembered it, and `_send_digest`
forgot it: a long digest over SMS raises an error.
"""

import enum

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


class Kind(enum.Enum):
    """What kind of notification this is. The second axis of the problem."""

    SIMPLE = enum.auto()
    URGENT = enum.auto()
    DIGEST = enum.auto()


def _clip(text: str, limit: int) -> str:
    return text[:limit]


class SwitchingNotifier:
    """Sends every kind over every channel, one branch per pair."""

    def __init__(self, transports: Transports) -> None:
        self._transports = transports

    def send(self, kind: Kind, channel: ChannelKind, to: Recipient,
             message: Message) -> DeliveryResult:
        match kind:
            case Kind.SIMPLE:
                return self._send_simple(channel, to, message)
            case Kind.URGENT:
                return self._send_urgent(channel, to, message)
            case Kind.DIGEST:
                return self._send_digest(channel, to, message)

    def _send_simple(self, channel: ChannelKind, to: Recipient, m: Message) -> DeliveryResult:
        match channel:
            case ChannelKind.EMAIL:
                ok = self._transports.smtp_send(to.email, m.subject, m.body)
                return DeliveryResult(ok, "email", to.email, m.body, 1)
            case ChannelKind.SMS:
                text = _clip(f"{m.subject}: {m.body}", Transports.SMS_LIMIT)
                ok = self._transports.sms_submit(to.phone, text)
                return DeliveryResult(ok, "sms", to.phone, text, 1)
            case ChannelKind.PUSH:
                payload = _clip(m.subject, Transports.PUSH_LIMIT)
                ok = self._transports.push_notify(to.device_token, payload)
                return DeliveryResult(ok, "push", to.device_token, payload, 1)

    def _send_urgent(self, channel: ChannelKind, to: Recipient, m: Message) -> DeliveryResult:
        # "Urgent" means: try once more if it fails. The retry is written out for every
        # channel, because there is nothing shared to put it on.
        match channel:
            case ChannelKind.EMAIL:
                ok = self._transports.smtp_send(to.email, m.subject, m.body)
                attempts = 1
                if not ok:
                    ok = self._transports.smtp_send(to.email, m.subject, m.body)
                    attempts = 2
                return DeliveryResult(ok, "email", to.email, m.body, attempts)
            case ChannelKind.SMS:
                text = _clip(f"URGENT {m.subject}: {m.body}", Transports.SMS_LIMIT)
                ok = self._transports.sms_submit(to.phone, text)
                attempts = 1
                if not ok:
                    ok = self._transports.sms_submit(to.phone, text)
                    attempts = 2
                return DeliveryResult(ok, "sms", to.phone, text, attempts)
            case ChannelKind.PUSH:
                payload = _clip(f"URGENT {m.subject}", Transports.PUSH_LIMIT)
                ok = self._transports.push_notify(to.device_token, payload)
                attempts = 1
                if not ok:
                    ok = self._transports.push_notify(to.device_token, payload)
                    attempts = 2
                return DeliveryResult(ok, "push", to.device_token, payload, attempts)

    def _send_digest(self, channel: ChannelKind, to: Recipient, m: Message) -> DeliveryResult:
        combined = f"Digest: {m.body}"
        match channel:
            case ChannelKind.EMAIL:
                ok = self._transports.smtp_send(to.email, "Your digest", combined)
                return DeliveryResult(ok, "email", to.email, combined, 1)
            case ChannelKind.SMS:
                # The 160-character rule is missing here. Nobody removed it: the person who
                # added digests did not know it existed. The vendor raises an error.
                ok = self._transports.sms_submit(to.phone, combined)
                return DeliveryResult(ok, "sms", to.phone, combined, 1)
            case ChannelKind.PUSH:
                payload = _clip(combined, Transports.PUSH_LIMIT)
                ok = self._transports.push_notify(to.device_token, payload)
                return DeliveryResult(ok, "push", to.device_token, payload, 1)


def stage_one() -> None:
    """Stage one: one class with a match on each axis; two sends work."""
    heading("Two axes, and three designs that tie them together")
    section("1. one class, a switch on each axis")
    log = TransportLog()
    notifier = SwitchingNotifier(Transports(log))
    akin = Recipient.of("Akin", ChannelKind.EMAIL)

    notifier.send(Kind.SIMPLE, ChannelKind.EMAIL, akin, short_message())
    notifier.send(Kind.URGENT, ChannelKind.SMS, akin, short_message())
    kinds, channels = len(Kind), len(ChannelKind)
    print(f"  works: {len(log)} messages on the wire")
    print(f"  but {kinds} kinds x {channels} channels = {kinds * channels} branches, "
          "in one method")


def forgotten_rule() -> None:
    """Stage one's failing request: a long digest over SMS, where the limit is missing."""
    section("1. one class, a switch on each axis")
    notifier = SwitchingNotifier(Transports(TransportLog()))
    akin = Recipient.of("Akin", ChannelKind.EMAIL)

    print("\n  the 160-character rule is stated in two of the three SMS branches, so:")
    try:
        notifier.send(Kind.DIGEST, ChannelKind.SMS, akin, long_message())
        print("  (no error)")
    except ValueError as error:
        print(f"  {type(error).__name__}: {error}")
        print("  nobody removed the rule from _send_digest - it was never added")
