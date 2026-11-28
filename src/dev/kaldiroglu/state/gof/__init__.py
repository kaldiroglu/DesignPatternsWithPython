"""GoF's own State example: a TCP connection (Design Patterns, pp. 305-313).

`common` holds how a run prints a log. `problem` is the connection that uses a `match` on
its state in every request. `solution` is GoF's design: `TCPConnection` passes each request
to a `TCPState`, and three shared state objects answer it.
"""
