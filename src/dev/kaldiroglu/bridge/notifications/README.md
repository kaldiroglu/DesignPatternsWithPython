*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Bridge — notifications over email, SMS and push

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A shop sends three kinds of notification: a simple one, an urgent one that retries, and a
digest that collects messages and sends them together. It sends them over three channels:
email, SMS and push. Each channel has its own rules: SMS allows 160 characters and has no
subject line, push allows 120, email allows 10,000.

The two lists change for different reasons. Marketing adds a kind of notification; a vendor
contract adds a channel. This is the main example of the Bridge: three designs without the
pattern, then the pattern, then two variations.

## The modules

| Module | What it shows |
|---|---|
| `domain` | The message, the recipient, the result of a send, and the vendor calls each channel makes |
| `switching` | Stage one: one class with a `match` on the kind and a `match` on the channel |
| `class_per_pair` | Stage two: a class for every pair of kind and channel |
| `inherited_channel` | Stage three: the notification inherits the channel from a base class |
| `classic` | The Bridge: a notification holds a channel |
| `factory` | Variation 1: a factory chooses the channel from the recipient's preference |
| `shared` | Variation 2: three notifications share one channel object |

## Stage one: a `match` on each axis

![Stage one](uml/Bridge%20-%20Notifications%20(Problem%20Switch)%20-%20Class%20Diagram.png)

`SwitchingNotifier` has one method for each kind, and each method has a `match` on the
channel: 3 kinds x 3 channels = 9 branches. It works. The SMS limit is written in each SMS
branch that remembered it, and the branch for digests did not: a long digest over SMS
raises `ValueError: SMS over 160 characters`. A test counts the branches and the limits in
the class's code.

## Stage two: a class for every pair

![Stage two](uml/Bridge%20-%20Notifications%20(Problem%20Class%20Per%20Pair)%20-%20Class%20Diagram.png)

Each class does one thing, and each one works. The retry loop, which is what "urgent"
means, is written in `UrgentEmailNotification` and again in `UrgentSmsNotification`. Three
kinds and three channels make nine classes; a fourth channel is three more, and a fourth
kind is three more.

## Stage three: the channel as a base class

![Stage three](uml/Bridge%20-%20Notifications%20(Problem%20Inherited%20Channel)%20-%20Class%20Diagram.png)

`EmailBoundUrgentNotification` inherits from `EmailSender`. It does not have a channel; it
is one. Bora's stored preference is SMS, and he gets an email, and the result says the send
was delivered. Nothing on the object can be changed to send him an SMS. GoF Motivation
drawback 2 (p. 152): "It makes client code platform-dependent."

## The Bridge

![The Bridge](uml/Bridge%20-%20Notifications%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Notification` | Abstraction | Holds a `NotificationChannel` in the `channel` attribute; `_dispatch` and `_fit` are written once |
| `SimpleNotification`, `UrgentNotification`, `DigestNotification` | RefinedAbstraction | Each kind, written once, for every channel |
| `NotificationChannel` | Implementor | A protocol: `name`, `max_body_length`, `supports_subject`, `address_of`, `deliver` |
| `EmailChannel`, `SmsChannel`, `PushChannel` | ConcreteImplementor | Each channel's rules and vendor calls |

The notification asks the channel for its limits; it never asks which channel it holds.
The module has no `isinstance` call, and a test reads its code to prove it. The digest
that failed in stage one keeps the SMS limit here without a line of its own.

Three kinds and three channels are six classes, not nine. A fourth channel is one class,
and every kind works with it at once: a test writes a fax channel that inherits nothing and
sends all three kinds over it. The channel can change on a notification that already
exists: `notification.channel = SmsChannel(transports)`.

The channel offers primitive operations, not notification operations. GoF Participants
(p. 154) say of the Implementor: "Typically the Implementor interface provides only
primitive operations, and Abstraction defines higher-level operations based on these
primitives."

## Variation 1: a factory chooses the channel

![The factory](uml/Bridge%20-%20Notifications%20(Factory)%20-%20Class%20Diagram.png)

GoF implementation issue 2 (creating the right Implementor object, p. 155) asks: "How,
when, and where do you decide which Implementor class to instantiate when there's more than
one?" Here a `PreferenceChannelFactory` decides from the recipient's stored preference, so
Akin gets an email, Bora an SMS and Ceyda a push message, from one call site.
`ChannelFactory` is a type alias for any callable from a recipient to a channel. When a
vendor goes down, `register(ChannelKind.PUSH, EmailChannel(...))` moves its traffic, and no
notification kind changes.

## Variation 2: one shared channel

![The shared channel](uml/Bridge%20-%20Notifications%20(Shared%20Channel)%20-%20Class%20Diagram.png)

GoF implementation issue 3 (sharing implementors) starts on p. 155. `PooledChannel` wraps
one channel and is handed to three notifications. They send three messages over one
connection. Whoever holds a notification cannot see the sharing, which is GoF consequence 3
(hiding implementation details from clients, p. 154). What it costs: the shared channel
holds shared state, so it takes a lock, and its failures belong to everybody using it.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `notifications-problem-stage-one` | `switching.stage_one` | Two sends that work, and 9 branches in one method |
| `notifications-problem-forgotten-rule` | `switching.forgotten_rule` | The long digest over SMS, and the `ValueError` |
| `notifications-problem-stage-two` | `class_per_pair.stage_two` | Two classes that work, and the count of classes |
| `notifications-problem-stage-three` | `inherited_channel.stage_three` | Bora's preference is SMS, and he gets an email |
| `notifications-combinations` | `classic.combinations` | Every kind over every channel, from six classes |
| `notifications-channel-rules` | `classic.channel_rules` | One long message, cut to each channel's limit |
| `notifications-swap` | `classic.swap` | The channel changes on a notification that exists |
| `notifications-factory-preference` | `factory.preference` | Three recipients, each reached the way they asked |
| `notifications-factory-kind-and-channel` | `factory.kind_and_channel` | The kind and the channel chosen separately |
| `notifications-factory-re-route` | `factory.re_route` | One line of configuration moves push traffic to email |
| `notifications-shared` | `shared.one_shared_channel` | Three notifications, one channel, one connection |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/bridge/test_notifications_problem.py tests/bridge/test_notifications_solution.py
uv run python -m dev.kaldiroglu.bridge notifications-problem-forgotten-rule
uv run python -m dev.kaldiroglu.bridge notifications-problem-stage-three
uv run python -m dev.kaldiroglu.bridge notifications-combinations
uv run python -m dev.kaldiroglu.bridge notifications-factory-preference
uv run python -m dev.kaldiroglu.bridge notifications-shared
```
