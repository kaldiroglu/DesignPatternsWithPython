"""The subsystem: four services that send a message and one logger that records each send.

All three stages use these classes as they are. The pattern changes who calls them, not
the classes themselves. Each `send` prints what a real service would send and returns
`True`; the settings each one takes stand for the settings a real service needs.

None of these classes knows about a facade. They can be used with one or without one.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime

type Clock = Callable[[], datetime]
"""Gives the time for the audit log. A test passes a fixed clock."""


def utc_now() -> datetime:
    """The clock the services use unless they are given another one."""
    return datetime.now(UTC)


SMS_LIMIT = 160
"""The most characters one SMS can carry. `SMSService` does not check it; its callers must."""


@dataclass(frozen=True)
class EmailService:
    """Subsystem class: sends emails through an SMTP server."""

    smtp_host: str
    smtp_port: int
    username: str
    password: str = field(repr=False)

    def send(self, to: str, subject: str, body: str) -> bool:
        print(f"[EMAIL] To: {to} | Subject: {subject}")
        return True


@dataclass(frozen=True)
class SMSService:
    """Subsystem class: sends text messages through an SMS provider. It sends any body it is
    given; the 160-character limit is a rule its callers must apply."""

    account_sid: str
    auth_token: str = field(repr=False)
    from_number: str

    def send(self, to_phone: str, body: str) -> bool:
        print(f"[SMS]   To: {to_phone} | Body: {body}")
        return True


@dataclass(frozen=True)
class SlackService:
    """Subsystem class: posts messages to a Slack channel through a webhook."""

    webhook_url: str

    def send(self, channel: str, body: str) -> bool:
        print(f"[SLACK] Channel: {channel} | Body: {body}")
        return True


@dataclass(frozen=True)
class PushNotificationService:
    """Subsystem class: sends push notifications to a device. It prints only the first eight
    characters of the device token."""

    firebase_credentials_path: str

    def send(self, device_token: str, title: str, body: str) -> bool:
        print(f"[PUSH]  Token: {device_token[:8]}*** | Title: {title}")
        return True


@dataclass(frozen=True)
class NotificationLogger:
    """Subsystem class: writes one audit record for each message sent."""

    log_file_path: str
    clock: Clock = utc_now

    def record(self, user_id: str, channel: str, success: bool) -> None:
        moment = f"{self.clock():%Y-%m-%dT%H:%M:%S.%fZ}"
        print(f"[LOG]   {moment} | user={user_id} channel={channel} success={success}")
