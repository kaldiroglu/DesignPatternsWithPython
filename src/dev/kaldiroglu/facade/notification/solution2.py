"""The notification facade, where the caller may also choose the channels.

In `solution1` every call uses every channel the user has. Here an order service wants
email and SMS, an alert service wants Slack and push, and a password reset must go by
email only. So `notify` takes `channels`, a `Channel` flag such as
`Channel.EMAIL | Channel.SMS`, and leaves it out to mean all of them.

The caller chooses which channels. The facade still decides how to send on each: it still
skips a contact detail the user does not have, still applies the SMS limit and the
do-not-disturb rule, still logs, and still keeps one failing service from stopping the
others. A channel the caller asks for and the user cannot receive on is skipped, not an
error.
"""

from collections.abc import Callable
from enum import Flag, auto

from dev.kaldiroglu.facade.notification.domain import (
    NotificationConfig,
    NotificationResult,
    User,
    sample_config,
)
from dev.kaldiroglu.facade.notification.services import (
    SMS_LIMIT,
    Clock,
    EmailService,
    NotificationLogger,
    PushNotificationService,
    SlackService,
    SMSService,
    utc_now,
)


class Channel(Flag):
    """The channels the facade can send on. Joined with `|`, they make a set of channels."""

    EMAIL = auto()
    SMS = auto()
    SLACK = auto()
    PUSH = auto()
    ALL = EMAIL | SMS | SLACK | PUSH


class NotificationFacade:
    """The Facade: the caller chooses which channels; the facade owns how to send."""

    def __init__(self, config: NotificationConfig, clock: Clock = utc_now) -> None:
        self._email = EmailService(config.smtp_host, config.smtp_port,
                                   config.smtp_username, config.smtp_password)
        self._sms = SMSService(config.twilio_sid, config.twilio_token,
                               config.twilio_from_number)
        self._slack = SlackService(config.slack_webhook_url)
        self._push = PushNotificationService(config.firebase_credentials_path)
        self._log = NotificationLogger(config.log_file_path, clock)

    def notify(self, user: User, title: str, body: str,
               channels: Channel = Channel.ALL) -> NotificationResult:
        """Sends `body` on each channel in `channels` that `user` can be reached on, and
        says which sends worked. With no `channels` it uses all of them, as `solution1`
        does."""
        results: dict[str, bool] = {}
        if Channel.EMAIL in channels and (email := user.email) is not None:
            self._attempt(results, user.id, "email",
                          lambda: self._email.send(email, title, body))
        if Channel.SMS in channels and (phone := user.phone) is not None:
            self._attempt(results, user.id, "sms",
                          lambda: len(body) <= SMS_LIMIT and self._sms.send(phone, body))
        if (Channel.SLACK in channels and (channel := user.slack_channel) is not None
                and not user.do_not_disturb):
            self._attempt(results, user.id, "slack",
                          lambda: self._slack.send(channel, body))
        if Channel.PUSH in channels and (token := user.device_token) is not None:
            self._attempt(results, user.id, "push",
                          lambda: self._push.send(token, title, body))
        return NotificationResult(results)

    def _attempt(self, results: dict[str, bool], user_id: str, channel: str,
                 send: Callable[[], bool]) -> None:
        """Sends on one channel and logs the outcome. An exception from the service counts
        as a failure on that channel and does not reach the client."""
        try:
            ok = send()
        except Exception:
            results[channel] = False
            return
        results[channel] = ok
        self._log.record(user_id, channel, ok)


class Client:
    """Three kinds of client in one class, each with its own channels."""

    def __init__(self, notifier: NotificationFacade) -> None:
        self._notifier = notifier

    def confirm_order(self, user: User, order_id: str) -> None:
        """An order service: email and SMS, because the customer reads them."""
        print(f"Order {order_id} confirmed.")

        title = f"Order #{order_id} Confirmed"
        body = f"Your order #{order_id} has been confirmed."

        result = self._notifier.notify(user, title, body, Channel.EMAIL | Channel.SMS)
        print(f"  → {result}")

    def fire_alert(self, user: User, alert_message: str) -> None:
        """An alert service: Slack and push, for the people on call."""
        print(f"ALERT: {alert_message}")

        result = self._notifier.notify(user, f"[ALERT] {alert_message}", alert_message,
                                       Channel.SLACK | Channel.PUSH)
        print(f"  → {result}")

    def send_reset_link(self, user: User, token: str) -> None:
        """A password reset service: email only, because of the security policy."""
        print(f"Password reset for {user.id}")

        body = f"Click here to reset: https://app.com/reset?t={token}"

        result = self._notifier.notify(user, "Password Reset", body, Channel.EMAIL)
        print(f"  → {result}")


def three_clients(clock: Clock = utc_now) -> None:
    """Each client chooses its channels: email and SMS, Slack and push, email only."""
    client = Client(NotificationFacade(sample_config(), clock))
    user = User("user_42", email="alice@example.com", phone="+15551234567",
                slack_channel="#alerts", device_token="dev_token_abc123")

    print("=== Order: email + SMS ===")
    client.confirm_order(user, "ORD-9876")

    print("\n=== Alert: slack + push ===")
    client.fire_alert(user, "CPU at 95% on prod-03")

    print("\n=== Password reset: email only ===")
    client.send_reset_link(user, "aB3xZ9kL")
