"""A citizen tells the Prime Minister about a problem, in four stages.

`pm1` has no proxy: the Prime Minister screens her own calls. `pm2` moves the screening
into a `Proxy` class that shares no type with the Prime Minister, so the citizen had to
change to accept it. `pm3` is the pattern: a `PM` protocol, a `RealPM` and a `ProxyPM`.
`pm4` makes the proxy create the real Prime Minister on the first call it forwards, and the
citizen knows only `PM`.
"""
