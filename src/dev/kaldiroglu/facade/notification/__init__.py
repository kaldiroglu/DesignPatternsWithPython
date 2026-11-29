"""Notifications sent by email, SMS, Slack and push, with an audit log: four services and a
logger that every class sending a notification must know.

`services` holds the five subsystem classes. All three stages use them, unchanged.
`problem` is the design without the pattern: a client that holds all five and applies the
channel rules itself. `domain` holds the values the facade works with: `User`,
`NotificationConfig` and `NotificationResult`. `solution1` is the Facade: one class, one
call, and the rules in one place. `solution2` is the same facade, where the caller may also
choose which channels to use.
"""
