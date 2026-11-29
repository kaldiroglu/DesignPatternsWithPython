"""Notifications with the Facade: the client holds one object and makes one call.

| GoF role          | Class                                 |
|-------------------|---------------------------------------|
| Facade            | `NotificationFacade`                  |
| subsystem classes | the five classes of `services`        |
| Client            | `Client`                              |

The facade takes four jobs away from every client: it builds the services from one
`NotificationConfig`, it chooses the channels from the `User`, it writes the audit record
for each send, and a service that raises an exception does not stop the other channels.
The services are the same classes the problem stage used.
"""

from collections.abc import Callable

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


class NotificationFacade:
    """The Facade: one unified entry point to the four services and the logger.

    It builds every subsystem object, so a client never names one, and it holds the channel
    rules, so a client cannot forget one.
    """

    def __init__(self, config: NotificationConfig, clock: Clock = utc_now) -> None:
        self._email = EmailService(config.smtp_host, config.smtp_port,
                                   config.smtp_username, config.smtp_password)
        self._sms = SMSService(config.twilio_sid, config.twilio_token,
                               config.twilio_from_number)
        self._slack = SlackService(config.slack_webhook_url)
        self._push = PushNotificationService(config.firebase_credentials_path)
        self._log = NotificationLogger(config.log_file_path, clock)

    def notify(self, user: User, title: str, body: str) -> NotificationResult:
        """Sends `body` on every channel `user` can be reached on, and says which sends
        worked. Email and push also send `title`. A body longer than one SMS is not sent as
        an SMS, and the result shows that channel as failed. Slack is left out while the
        user does not want to be disturbed."""
        results: dict[str, bool] = {}
        if (email := user.email) is not None:
            self._attempt(results, user.id, "email",
                          lambda: self._email.send(email, title, body))
        if (phone := user.phone) is not None:
            self._attempt(results, user.id, "sms",
                          lambda: len(body) <= SMS_LIMIT and self._sms.send(phone, body))
        if (channel := user.slack_channel) is not None and not user.do_not_disturb:
            self._attempt(results, user.id, "slack",
                          lambda: self._slack.send(channel, body))
        if (token := user.device_token) is not None:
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
    """The same client as in the problem stage, with one dependency instead of five. A new
    channel added to the facade changes no line here."""

    def __init__(self, notifier: NotificationFacade) -> None:
        self._notifier = notifier

    def confirm_order(self, user: User, order_id: str) -> None:
        print(f"Order {order_id} confirmed.")

        title = f"Order #{order_id} Confirmed"
        body = f"Your order #{order_id} has been confirmed."

        result = self._notifier.notify(user, title, body)
        print(f"Notification result: {result}")


def confirm_an_order(clock: Clock = utc_now) -> None:
    """With the facade: the client makes one call and gets one result."""
    client = Client(NotificationFacade(sample_config(), clock))
    user = User("user_42", email="alice@example.com", phone="+15551234567",
                slack_channel="#orders", device_token="dev_token_abc123")
    client.confirm_order(user, "ORD-9876")
