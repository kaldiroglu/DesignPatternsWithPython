"""A pool is not a flyweight: what the two factories return settles it.

The pool is filled at once and nothing in these tests waits for another thread, so a
borrow that times out is one that no release could have answered.
"""

import dataclasses
import re

import pytest
from printed import by

from dev.kaldiroglu.flyweight.book.correct import Character, CharacterFactory
from dev.kaldiroglu.flyweight.pool import connections
from dev.kaldiroglu.flyweight.pool.connections import (
    POOL_SIZE,
    REQUESTS,
    ConnectionPool,
    PooledConnection,
)

_REQUEST = re.compile(r"Request #(\d+) got conn #(\d+) \(available: \d+\)")


def quiet_pool(size: int) -> ConnectionPool:
    """A pool for these tests. What it prints while it opens is checked by one test
    only."""
    pools: list[ConnectionPool] = []
    by(lambda: pools.append(ConnectionPool(size)))
    return pools[0]


def test_a_flyweight_is_shared() -> None:
    """a flyweight factory returns the same object twice: both holders have it at once"""
    flyweights = CharacterFactory()

    first = flyweights.create_character("e", False)
    second = flyweights.create_character("e", False)

    assert first is second
    assert len(flyweights) == 1


def test_a_pooled_connection_is_held_by_one_caller() -> None:
    """a pool returns a different object, because the first is still in use"""
    pool = quiet_pool(2)

    first = pool.borrow(0.1)
    second = pool.borrow(0.1)

    assert first is not None and second is not None
    assert first is not second


def test_a_pool_runs_out_and_a_flyweight_factory_does_not() -> None:
    """a pool of one gives the second caller nothing; a flyweight factory serves a
    thousand callers the same object"""
    pool = quiet_pool(1)

    only = pool.borrow(0.1)
    none = pool.borrow(0.05)

    assert only is not None
    assert none is None

    flyweights = CharacterFactory()
    served = [flyweights.create_character("e", False) for _ in range(1_000)]
    assert len({id(character) for character in served}) == 1


def test_only_the_pool_takes_objects_back() -> None:
    """a pooled connection must be given back; a flyweight factory has nothing of the
    kind"""
    assert callable(ConnectionPool.release)
    assert not any(hasattr(CharacterFactory, name) for name in ("release", "return_to"))


def test_a_pooled_connection_changes_and_a_flyweight_does_not() -> None:
    """a pooled connection changes when it is lent; a flyweight is frozen and has no
    setter"""
    pool = quiet_pool(1)
    connection = pool.borrow(0.1)
    assert connection is not None
    marks = [name for name in vars(PooledConnection) if name.startswith("mark")]

    assert marks == ["mark_in_use", "mark_free"]
    assert connection.in_use
    assert not any(name.startswith("set") for name in vars(Character))
    with pytest.raises(dataclasses.FrozenInstanceError):
        CharacterFactory().create_character("e", False).upper_case = True  # type: ignore[misc]


def test_closing_a_connection_gives_it_back() -> None:
    """closing a borrowed connection gives it back, and so does leaving a with block"""
    pool = quiet_pool(1)

    connection = pool.borrow(0.1)
    assert connection is not None
    assert pool.available == 0
    connection.close()
    assert pool.available == 1

    with pool.borrow(0.1) as again:  # type: ignore[union-attr]
        assert again is connection
        assert pool.available == 0
    assert pool.available == 1


def test_a_second_release_does_nothing() -> None:
    """closing or releasing twice gives the connection back once: two connections, never
    three in the queue, and never one to two callers"""
    pool = quiet_pool(2)

    connection = pool.borrow(0.1)
    assert connection is not None
    connection.close()
    connection.close()
    pool.release(connection)

    assert pool.available == 2
    first, second = pool.borrow(0.1), pool.borrow(0.1)
    assert first is not None and second is not None and first is not second


def test_the_pool_opens_its_connections_once() -> None:
    """a pool of three opens three connections, numbered from 1, and says so"""
    printed = by(lambda: ConnectionPool(3))

    assert printed == [
        "  [pool] Created connection #1 (expensive!)",
        "  [pool] Created connection #2 (expensive!)",
        "  [pool] Created connection #3 (expensive!)",
        "  [pool] Initialized with 3 connections",
        "",
    ]


def test_the_run() -> None:
    """the pool run: the ten requests come in the order the threads run, so they are
    checked as a set; with no time limit every request is served, and the lines around
    them are exact"""
    printed = by(lambda: connections.ten_requests(timeout=None))
    head, requests, tail = printed[:5], printed[5:5 + REQUESTS], printed[5 + REQUESTS:]
    matches = [_REQUEST.fullmatch(line) for line in requests]

    assert head == [
        "  [pool] Created connection #1 (expensive!)",
        "  [pool] Created connection #2 (expensive!)",
        "  [pool] Created connection #3 (expensive!)",
        "  [pool] Initialized with 3 connections",
        "",
    ]
    assert all(matches)
    assert sorted(int(m.group(1)) for m in matches if m) == list(range(REQUESTS))
    assert {int(m.group(2)) for m in matches if m} <= set(range(1, POOL_SIZE + 1))
    assert tail == [
        "",
        "Finished cleanly     : True",
        "Requests served      : 10",
        "Requests timed out   : 0",
        "Connections created  : 3",
        "Available at the end : 3",
        "",
        "Three connections served 10 requests - one at a time each, and every one had to "
        "be given back.",
        "A flyweight is held by everybody at once and is never given back.",
    ]
