"""The values the notification facade works with, in both solutions: the user it sends to,
the settings it builds its services from, and the result it gives back.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True)
class User:
    """The person a notification goes to. A contact detail the user does not have is `None`,
    and the facade reads these fields to decide which channels to use."""

    id: str
    email: str | None = None
    phone: str | None = None
    slack_channel: str | None = None
    device_token: str | None = None
    do_not_disturb: bool = False


@dataclass(frozen=True)
class NotificationConfig:
    """Every setting the subsystem needs, in one object, so that no client holds a password
    or a server name."""

    smtp_host: str
    smtp_port: int
    smtp_username: str
    smtp_password: str = field(repr=False)
    twilio_sid: str
    twilio_token: str = field(repr=False)
    twilio_from_number: str
    slack_webhook_url: str
    firebase_credentials_path: str
    log_file_path: str


@dataclass(frozen=True)
class NotificationResult:
    """What one call to the facade did: for each channel it tried, whether the message went.

    The channels are kept in the order the facade tried them. A channel the facade did not
    try is not in `results` at all.
    """

    results: Mapping[str, bool]

    @property
    def all_succeeded(self) -> bool:
        return all(self.results.values())


def sample_config() -> NotificationConfig:
    """The settings the sample runs of both solutions use."""
    return NotificationConfig(
        "smtp.company.com", 587, "noreply", "***",
        "AC123", "token", "+1555000",
        "https://hooks.slack.com/...",
        "/secrets/firebase.json",
        "/var/log/notifications.log",
    )
