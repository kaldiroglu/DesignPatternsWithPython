*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Facade — notifications

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main example of the Facade pattern. A system sends notifications by email, SMS, Slack
and push, and writes an audit record for each one. Without a facade, every class that
sends a notification holds all five subsystem objects and applies the channel rules
itself. With a facade, it holds one object and makes one call.

## The modules

| Module | What it holds |
|---|---|
| `services` | The subsystem: `EmailService`, `SMSService`, `SlackService`, `PushNotificationService` and `NotificationLogger`. All three stages use these same classes. |
| `problem` | The design without the pattern: a `Client` with five dependencies |
| `domain` | The values the facade uses: `User`, `NotificationConfig`, `NotificationResult` |
| `solution1` | The Facade: `NotificationFacade`, and a `Client` with one dependency |
| `solution2` | The same facade, where the caller may also choose the channels |

![Notifications](uml/Facade%20-%20Notification%20-%20Class%20Diagram.png)

## Without the pattern

`problem.Client` stands for every class that sends a notification: an order service, a
payment service, an alert service. Each one:

- holds one object of every subsystem class, and takes all of them in its constructor;
- applies the rules itself: skip a contact detail that is empty, skip Slack while the user
  does not want to be disturbed, and skip an SMS body longer than 160 characters
  (`SMS_LIMIT`);
- so writes the rules again in each class. The services do not help: `SMSService.send`
  sends a body of any length.

## With the pattern

| GoF role | Class |
|---|---|
| Facade | `NotificationFacade` |
| subsystem classes | the five classes in `services` |
| Client | `Client` |

`NotificationFacade` takes four jobs away from its clients:

1. It builds the five subsystem objects from one `NotificationConfig`.
2. It chooses the channels from the `User`: a contact detail that is `None` is skipped,
   Slack is skipped while `do_not_disturb` is true, and a body longer than one SMS is not
   sent as an SMS. The result shows that SMS as failed.
3. It writes one audit record for each send.
4. A service that raises an exception counts as a failure on its channel, and the other
   channels still send.

`notify` returns a `NotificationResult`: for each channel it tried, whether the message
went, in the order it tried them. `all_succeeded` is true only when every one went.

`solution2` adds a `channels` parameter. `Channel` is an `enum.Flag`, so a caller writes
`Channel.EMAIL | Channel.SMS`; leaving it out means `Channel.ALL`. An order service sends
by email and SMS, an alert service by Slack and push, and a password reset by email only.
The caller chooses which channels; the facade still decides how to send on each. A channel
the caller asks for and the user cannot receive on is skipped, not an error.

The services module imports neither solution: the subsystem knows nothing about the
facade, so it can still be used without one.

## The runs

The audit records print the time of each send. The tests give these runs a fixed clock.

| Run name | Function | What it prints |
|---|---|---|
| `notification-problem` | `problem.confirm_an_order` | The four sends and their audit records |
| `notification` | `solution1.confirm_an_order` | The same sends, and one `NotificationResult` |
| `notification-channels` | `solution2.three_clients` | Three clients, each with its own channels |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/facade/test_notification.py
uv run python -m dev.kaldiroglu.facade notification-problem
uv run python -m dev.kaldiroglu.facade notification
uv run python -m dev.kaldiroglu.facade notification-channels
```
