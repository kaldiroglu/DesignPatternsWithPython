"""A connection pool: ten requests at once, competing for three connections.

This is an object pool, not a flyweight. The pool hands out objects that already exist,
and that is the only thing it has in common with a flyweight factory:

- A connection is held by one caller at a time. A flyweight is held by all of them at
  once.
- A connection changes: it is in use or free. A flyweight is frozen.
- A connection must be given back with `release`, or by leaving a `with` block. Nobody
  gives a flyweight back.
- A pool can run out, and then `borrow` waits and returns `None`. A flyweight factory
  cannot run out.

A pooled connection is also a proxy, in the smart reference sense of GoF's Proxy
(Applicability, p. 209): `close` means "I am finished with it", not "close the socket".
"""

import itertools
import queue
import threading
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor, wait
from types import TracebackType

REQUESTS = 10
POOL_SIZE = 3
TIMEOUT_SECONDS = 0.5
WORK_SECONDS = 0.02


class PooledConnection:
    """A database connection that is expensive to open, so it is opened once and reused.

    It is in use or free, and that flag is changed under a lock, so a connection is given
    back only once however many times it is released.
    """

    def __init__(self, pool: "ConnectionPool", number: int) -> None:
        self._pool = pool
        self.id = number
        self._in_use = False
        self._lock = threading.Lock()
        # A real system opens a socket here, then a secure channel, then logs in.
        print(f"  [pool] Created connection #{number} (expensive!)")

    @property
    def in_use(self) -> bool:
        return self._in_use

    def mark_in_use(self) -> None:
        with self._lock:
            self._in_use = True

    def mark_free(self) -> bool:
        """Frees the connection, and is true only for the call that freed it, so a second
        release does nothing."""
        with self._lock:
            was_in_use, self._in_use = self._in_use, False
        return was_in_use

    def query(self, sql: str) -> str:
        # A real system sends the query and reads the rows.
        return f"result of '{sql}' via conn #{self.id}"

    def close(self) -> None:
        """Gives this connection back to its pool."""
        self._pool.release(self)

    def __enter__(self) -> "PooledConnection":
        return self

    def __exit__(self, kind: type[BaseException] | None, error: BaseException | None,
                 traceback: TracebackType | None) -> None:
        self.close()


class ConnectionPool:
    """Opens `size` connections once, and lends each one to one caller at a time."""

    def __init__(self, size: int) -> None:
        self._available: queue.Queue[PooledConnection] = queue.Queue(maxsize=size)
        ids: Iterator[int] = itertools.count(1)
        self.created = 0
        for _ in range(size):
            self._available.put(PooledConnection(self, next(ids)))
            self.created += 1
        print(f"  [pool] Initialized with {size} connections\n")

    def borrow(self, timeout: float | None) -> PooledConnection | None:
        """Lends a free connection. It waits up to `timeout` seconds, or for ever when
        `timeout` is `None`, and returns `None` if no connection came free."""
        try:
            connection = self._available.get(timeout=timeout)
        except queue.Empty:
            return None
        connection.mark_in_use()
        return connection

    def release(self, connection: PooledConnection) -> None:
        """Takes a connection back. A connection already given back is not taken twice."""
        if connection.mark_free():
            self._available.put(connection)

    @property
    def available(self) -> int:
        return self._available.qsize()


def ten_requests(timeout: float | None = TIMEOUT_SECONDS) -> None:
    """Not a flyweight: three connections serve ten requests, one caller at a time."""
    pool = ConnectionPool(POOL_SIZE)
    served = timed_out = 0
    lock = threading.Lock()

    def serve(request_id: int) -> None:
        nonlocal served, timed_out
        connection = pool.borrow(timeout)
        if connection is None:
            with lock:
                timed_out += 1
                print(f"Request #{request_id} timed out waiting for a connection")
            return
        try:
            with lock:
                print(f"Request #{request_id} got conn #{connection.id} "
                      f"(available: {pool.available})")
            connection.query(f"SELECT * FROM orders WHERE id={request_id}")
            time.sleep(WORK_SECONDS)
        finally:
            pool.release(connection)  # the half a flyweight never needs
            with lock:
                served += 1

    with ThreadPoolExecutor(max_workers=REQUESTS) as executor:
        futures = [executor.submit(serve, request_id) for request_id in range(REQUESTS)]
        _, not_done = wait(futures, timeout=10)

    print()
    print(f"Finished cleanly     : {not not_done}")
    print(f"Requests served      : {served}")
    print(f"Requests timed out   : {timed_out}")
    print(f"Connections created  : {pool.created}")
    print(f"Available at the end : {pool.available}")
    print()
    print(f"Three connections served {served} requests - one at a time each, "
          "and every one had to be given back.")
    print("A flyweight is held by everybody at once and is never given back.")
