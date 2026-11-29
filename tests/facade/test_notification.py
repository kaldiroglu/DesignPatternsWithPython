"""Notifications without a facade and with one: the client's dependencies shrink from every
service to one object, and the channel rules stop being written again in each client.
"""

import ast
import inspect
from datetime import UTC, datetime
from typing import Any

import pytest
from printed import SRC, by, held_by

from dev.kaldiroglu.facade.notification import problem, services, solution1, solution2
from dev.kaldiroglu.facade.notification.domain import NotificationConfig, User
from dev.kaldiroglu.facade.notification.services import (
    SMS_LIMIT,
    EmailService,
    NotificationLogger,
    PushNotificationService,
    SlackService,
    SMSService,
)
from dev.kaldiroglu.facade.notification.solution2 import Channel

MOMENT = datetime(2026, 11, 29, 16, 24, 21, 317519, tzinfo=UTC)
STAMP = "2026-11-29T16:24:21.317519Z"


def fixed_clock() -> datetime:
    return MOMENT


def config() -> NotificationConfig:
    return NotificationConfig(
        "smtp.example.com", 587, "user", "pass",
        "sid", "token", "+900000000",
        "https://hooks.example.com/x", "/tmp/firebase.json", "/tmp/notify.log")


def reachable() -> User:
    return User("u-1", email="a@example.com", phone="+905550000", slack_channel="#ops",
                device_token="tok")


def subsystem_classes() -> set[type]:
    """Every class the services module defines: the four services and the logger."""
    return {value for value in vars(services).values()
            if inspect.isclass(value) and value.__module__ == services.__name__}


class ChannelLog:
    """A logger for these tests: it keeps the channel of each record and prints nothing."""

    def __init__(self) -> None:
        self.channels: list[str] = []

    def record(self, user_id: str, channel: str, success: bool) -> None:
        self.channels.append(channel)


def problem_client(logger: Any) -> problem.Client:
    return problem.Client(EmailService("smtp.example.com", 587, "user", "pass"),
                          SMSService("sid", "token", "+900000000"),
                          SlackService("https://hooks.example.com/x"),
                          PushNotificationService("/tmp/firebase.json"),
                          logger)


# ------------------------------------------------------------------ the problem


def test_the_client_carries_the_whole_subsystem() -> None:
    """without the facade a client holds one object of every subsystem class, and takes
    each of them in its constructor"""
    client = problem_client(NotificationLogger("/tmp/notify.log", fixed_clock))
    parameters = inspect.signature(problem.Client).parameters.values()

    assert {type(held) for held in held_by(client)} == subsystem_classes()
    assert len(held_by(client)) == len(subsystem_classes())
    assert {parameter.annotation for parameter in parameters} == subsystem_classes()
    assert len(parameters) == len(subsystem_classes())


def test_the_client_applies_the_rules_itself(capsys: pytest.CaptureFixture[str]) -> None:
    """without the facade the client, not the service, applies the do-not-disturb rule and
    the SMS limit"""
    log = ChannelLog()
    client = problem_client(log)
    channels = log.channels

    # The services apply no rule: the SMS service sends a body one character too long.
    assert SMSService("sid", "token", "+900000000").send("+905550000", "x" * (SMS_LIMIT + 1))

    # Do-not-disturb: the client itself leaves Slack out.
    client.confirm_order("u-1", None, None, "#ops", None, False, "ORD-1")
    assert channels == ["slack"]
    channels.clear()
    client.confirm_order("u-1", None, None, "#ops", None, True, "ORD-1")
    assert channels == []

    # The SMS limit: the body is "Your order #<id> has been confirmed.", so an id this
    # long gives a body of exactly the limit, and one more character goes over it.
    fitting = "x" * (SMS_LIMIT - len("Your order # has been confirmed."))
    client.confirm_order("u-1", None, "+905550000", None, None, False, fitting)
    assert channels == ["sms"]
    channels.clear()
    client.confirm_order("u-1", None, "+905550000", None, None, False, fitting + "x")
    assert channels == []
    capsys.readouterr()


def test_with_the_facade_the_client_holds_one_object() -> None:
    """and with it, one: the facade, and nothing else"""
    facade = solution1.NotificationFacade(config(), fixed_clock)
    client = solution1.Client(facade)

    assert held_by(client) == [facade]


# ------------------------------------------------------------------ solution 1


def test_one_call_reaches_every_channel(capsys: pytest.CaptureFixture[str]) -> None:
    """one call reaches every channel the user can be reached on"""
    result = solution1.NotificationFacade(config(), fixed_clock).notify(
        reachable(), "Order confirmed", "Your order is on its way")

    assert list(result.results) == ["email", "sms", "slack", "push"]
    assert result.all_succeeded
    capsys.readouterr()


def test_the_rules_live_in_the_facade(capsys: pytest.CaptureFixture[str]) -> None:
    """the rules live in the facade, so no client can forget them"""
    facade = solution1.NotificationFacade(config(), fixed_clock)

    quiet = User("u-2", email="a@example.com", slack_channel="#ops", do_not_disturb=True)
    assert "slack" not in facade.notify(quiet, "t", "b").results

    texter = User("u-3", phone="+905550000")
    too_long = facade.notify(texter, "t", "x" * (SMS_LIMIT + 1))
    assert too_long.results["sms"] is False
    assert not too_long.all_succeeded, "a message that was not sent is not a success"
    assert facade.notify(texter, "t", "x" * SMS_LIMIT).results["sms"] is True
    capsys.readouterr()


def test_solution_two_also_reports_a_too_long_sms(capsys: pytest.CaptureFixture[str]) -> None:
    """solution 2 also reports an SMS it could not send as a failure"""
    facade = solution2.NotificationFacade(config(), fixed_clock)

    too_long = facade.notify(User("u-3", phone="+905550000"), "t", "x" * (SMS_LIMIT + 1))

    assert too_long.results["sms"] is False
    assert not too_long.all_succeeded
    capsys.readouterr()


def test_a_user_with_no_contact_details_reaches_nothing() -> None:
    """a user with no contact details reaches nothing, and nothing raises"""
    result = solution1.NotificationFacade(config(), fixed_clock).notify(User("u-4"), "t", "b")

    assert result.results == {}


def test_a_failing_service_does_not_stop_the_others(
        monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """a service that raises counts as a failure on its channel, is not logged, and the
    other channels still send"""
    def broken(*_: object) -> bool:
        raise ConnectionError("mail server down")

    monkeypatch.setattr(EmailService, "send", broken)
    result = solution1.NotificationFacade(config(), fixed_clock).notify(reachable(), "t", "b")

    assert result.results == {"email": False, "sms": True, "slack": True, "push": True}
    assert "channel=email" not in capsys.readouterr().out


# ------------------------------------------------------------------ solution 2


def test_the_caller_may_choose_a_subset_of_channels(capsys: pytest.CaptureFixture[str]) -> None:
    """solution 2 lets the caller choose a subset of channels"""
    facade = solution2.NotificationFacade(config(), fixed_clock)

    only = facade.notify(reachable(), "t", "b", Channel.EMAIL | Channel.SLACK)

    assert list(only.results) == ["email", "slack"]
    capsys.readouterr()


def test_no_channels_means_all_of_them(capsys: pytest.CaptureFixture[str]) -> None:
    """and leaving the channels out still means all of them"""
    facade = solution2.NotificationFacade(config(), fixed_clock)

    assert list(facade.notify(reachable(), "t", "b").results) == [
        channel.name.lower() for channel in Channel]
    assert inspect.signature(facade.notify).parameters["channels"].default is Channel.ALL
    capsys.readouterr()


def test_a_channel_the_user_cannot_receive_on_is_skipped(
        capsys: pytest.CaptureFixture[str]) -> None:
    """choosing a channel the user cannot receive on is not an error"""
    facade = solution2.NotificationFacade(config(), fixed_clock)
    email_only = User("u-5", email="a@example.com")

    result = facade.notify(email_only, "t", "b", Channel.EMAIL | Channel.SMS)

    assert list(result.results) == ["email"]
    capsys.readouterr()


# ------------------------------------------------------------------ the shape


def imported_modules(path: str) -> set[str]:
    """Every module a source file imports, read from its syntax tree, not its text."""
    tree = ast.parse((SRC / path).read_text(encoding="utf-8"))
    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
            modules |= {f"{node.module}.{alias.name}" for alias in node.names}
        elif isinstance(node, ast.Import):
            modules |= {alias.name for alias in node.names}
    return modules


def test_the_subsystem_knows_nothing_about_the_facade() -> None:
    """the services module imports neither solution, so the services can be used with no
    facade at all"""
    imported = imported_modules("dev/kaldiroglu/facade/notification/services.py")

    assert not {name for name in imported
                if name.startswith((solution1.__name__, solution2.__name__))}


# ------------------------------------------------------------------ the runs

PROBLEM_LINES = [
    "Order ORD-9876 confirmed.",
    "[EMAIL] To: alice@example.com | Subject: Order #ORD-9876 Confirmed",
    f"[LOG]   {STAMP} | user=user_42 channel=email success=True",
    "[SMS]   To: +15551234567 | Body: Your order #ORD-9876 has been confirmed.",
    f"[LOG]   {STAMP} | user=user_42 channel=sms success=True",
    "[SLACK] Channel: #orders | Body: Your order #ORD-9876 has been confirmed.",
    f"[LOG]   {STAMP} | user=user_42 channel=slack success=True",
    "[PUSH]  Token: dev_toke*** | Title: Order #ORD-9876 Confirmed",
    f"[LOG]   {STAMP} | user=user_42 channel=push success=True",
]


def test_the_problem_run() -> None:
    """without the facade: four sends, each with its audit record"""
    assert by(lambda: problem.confirm_an_order(fixed_clock)) == PROBLEM_LINES


def test_the_facade_run() -> None:
    """with the facade: the same sends and records, and one result for the client"""
    assert by(lambda: solution1.confirm_an_order(fixed_clock)) == [
        *PROBLEM_LINES,
        "Notification result: NotificationResult(results="
        "{'email': True, 'sms': True, 'slack': True, 'push': True})",
    ]


def test_the_channels_run() -> None:
    """three clients, each with its own channels"""
    assert by(lambda: solution2.three_clients(fixed_clock)) == [
        "=== Order: email + SMS ===",
        "Order ORD-9876 confirmed.",
        "[EMAIL] To: alice@example.com | Subject: Order #ORD-9876 Confirmed",
        f"[LOG]   {STAMP} | user=user_42 channel=email success=True",
        "[SMS]   To: +15551234567 | Body: Your order #ORD-9876 has been confirmed.",
        f"[LOG]   {STAMP} | user=user_42 channel=sms success=True",
        "  → NotificationResult(results={'email': True, 'sms': True})",
        "",
        "=== Alert: slack + push ===",
        "ALERT: CPU at 95% on prod-03",
        "[SLACK] Channel: #alerts | Body: CPU at 95% on prod-03",
        f"[LOG]   {STAMP} | user=user_42 channel=slack success=True",
        "[PUSH]  Token: dev_toke*** | Title: [ALERT] CPU at 95% on prod-03",
        f"[LOG]   {STAMP} | user=user_42 channel=push success=True",
        "  → NotificationResult(results={'slack': True, 'push': True})",
        "",
        "=== Password reset: email only ===",
        "Password reset for user_42",
        "[EMAIL] To: alice@example.com | Subject: Password Reset",
        f"[LOG]   {STAMP} | user=user_42 channel=email success=True",
        "  → NotificationResult(results={'email': True})",
    ]
