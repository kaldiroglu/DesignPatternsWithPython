*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Not a flyweight — an object pool

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

This example is kept as a counter-example. A pool of database connections is the thing
most often called a flyweight that is not one. Both hand out objects that already exist,
and that is all they have in common.

## The module

| Module | What it holds |
|---|---|
| `connections` | `ConnectionPool`, `PooledConnection`, and the run |

![An object pool](uml/Not%20Flyweight%20-%20Object%20Pool%20-%20Class%20Diagram.png)

## Why it is not a flyweight

| | Flyweight | Object pool |
|---|---|---|
| How many hold one object at once | Many, at the same time | One |
| Does it change? | No: being frozen is what makes sharing safe | Yes: it is in use or free, and it carries a transaction |
| Is it given back? | Never: there is nothing to give back | Always: `release`, or leaving a `with` block |
| What it saves | Memory: one copy of repeated state | Time: an expensive setup, done once and reused |
| Can it run out? | No | Yes: `borrow` waits, then returns `None` |

The first row decides it. A flyweight is shared at the same time: the letter "e" is in a
thousand places of a document at once, and that is safe because it is frozen and holds no
context. A pooled connection is lent to one caller at a time; lending it to two would be
a bug, because it carries a transaction.

A pooled connection is also a proxy, in the smart reference sense of GoF's Proxy
(Applicability, p. 209): `close` means "I am finished with it", not "close the socket".
Object Pool is not one of GoF's patterns.

## The code

- `ConnectionPool` opens its connections once and keeps the free ones in a
  `queue.Queue`. `borrow(timeout)` waits up to `timeout` seconds, or for ever with `None`,
  and returns `None` if no connection came free. `release` takes a connection back.
- `PooledConnection` is in use or free. The flag changes under a lock, and `mark_free` is
  true only for the call that freed it, so closing a connection twice gives it back once.
  It is a context manager, so a `with` block cannot keep it.
- The run sends ten requests, on ten threads, to a pool of three. Each request holds its
  connection for 20 ms.

The request lines come in the order the threads run, so they change from one run to the
next. The tests run the pool with no time limit, check the request lines as a set, and
check every other line exactly.

## What to take from it

Before calling something a flyweight, ask whether two holders at the same time is correct
or a bug. If it is a bug, it is a pool.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `pool` | `connections.ten_requests` | Three connections opened, ten requests served one caller at a time, and three connections back at the end |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/flyweight/test_pool.py
uv run python -m dev.kaldiroglu.flyweight pool
```
