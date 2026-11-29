"""An order system sends notifications: what it says, and how the message goes out.

The kinds (simple, urgent, digest) come from the product team. The channels (email, SMS,
push) come from users, contracts and vendors. The two lists change for unrelated reasons.

`domain` holds the values, the three vendor services and the log that records every
send. `switching`, `class_per_pair` and `inherited_channel` are the three designs without
the pattern. `classic` is the Bridge. `factory` lets a factory choose the channel, and
`shared` lets many notifications share one channel object.
"""
