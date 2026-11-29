"""Notifications without the pattern: the client holds every service and applies every rule.

`Client` stands for every class in a system that sends a notification: an order service, a
payment service, an alert service. Each of them looks like this one:

- It holds all five subsystem objects, the four services and the logger, for one job.
- It applies the channel rules itself: skip an empty contact detail, skip Slack when the
  user does not want to be disturbed, skip an SMS body longer than 160 characters.
- So the rules are written again in every such class, and a class that forgets one breaks
  it with no error. The services cannot help: `SMSService.send` sends any body.
- And every caller builds the five objects with their settings, so the settings are
  written in many places too.
"""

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


class Client:
    """A client of the subsystem with no facade: five dependencies for one responsibility."""

    def __init__(self, email_service: EmailService, sms_service: SMSService,
                 slack_service: SlackService, push_service: PushNotificationService,
                 logger: NotificationLogger) -> None:
        self._email_service = email_service
        self._sms_service = sms_service
        self._slack_service = slack_service
        self._push_service = push_service
        self._logger = logger

    def confirm_order(self, user_id: str, user_email: str | None, user_phone: str | None,
                      user_slack: str | None, user_device_token: str | None, dnd: bool,
                      order_id: str) -> None:
        """Confirms an order, then tells the user on every channel the user can be reached
        on. Every class that sends a notification repeats the second half of this method."""
        print(f"Order {order_id} confirmed.")

        subject = f"Order #{order_id} Confirmed"
        body = f"Your order #{order_id} has been confirmed."

        if user_email:
            ok = self._email_service.send(user_email, subject, body)
            self._logger.record(user_id, "email", ok)
        if user_phone and len(body) <= SMS_LIMIT:
            ok = self._sms_service.send(user_phone, body)
            self._logger.record(user_id, "sms", ok)
        if user_slack and not dnd:
            ok = self._slack_service.send(user_slack, body)
            self._logger.record(user_id, "slack", ok)
        if user_device_token:
            ok = self._push_service.send(user_device_token, subject, body)
            self._logger.record(user_id, "push", ok)


def confirm_an_order(clock: Clock = utc_now) -> None:
    """Without the facade: the client builds five services and sends on four channels."""
    # Every client repeats this construction, with these settings.
    email = EmailService("smtp.company.com", 587, "noreply", "***")
    sms = SMSService("AC123", "token", "+1555000")
    slack = SlackService("https://hooks.slack.com/...")
    push = PushNotificationService("/secrets/firebase.json")
    log = NotificationLogger("/var/log/notifications.log", clock)

    client = Client(email, sms, slack, push, log)
    client.confirm_order("user_42", "alice@example.com", "+15551234567",
                         "#orders", "dev_token_abc123", False, "ORD-9876")
