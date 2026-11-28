*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# State — GoF's own example

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 305-313. A TCP connection is closed, listening or established, and it
answers each request differently in each state.

![GoF's TCP connection](uml/State%20-%20TCP%20Connection%20(GoF)%20-%20Class%20Diagram.png)

## The modules

| Module | What is in it |
|---|---|
| `common.py` | `listed()`, which prints a log as `[a, b, c]`. |
| `problem.py` | `TCPConnection` before the pattern: every request is a `match` over the three states. |
| `solution.py` | GoF's design: `TCPConnection`, `TCPState` and the three states, and two runs. |

## After the pattern — `solution.py`

| Class | GoF role | What it does |
|---|---|---|
| `TCPConnection` | Context | Passes every request to its state. `_change_state` starts with an underscore: only the states call it. |
| `TCPState` | State | An abstract base class. Every request is ignored by default; `name` is the one abstract member. |
| `TCPClosed`, `TCPListen`, `TCPEstablished` | ConcreteState | Each overrides what it answers and moves to the next state. |

**One object per state.** A state holds no data: each class has `__slots__ = ()`, so its
objects cannot hold any. One object of each serves every connection: the module constants
`CLOSED`, `LISTEN` and `ESTABLISHED`. This is GoF implementation issue 3 (creating and
destroying State objects): create the states once and never destroy them. GoF make each
state a Singleton; in Python a module-level object is the usual way to have one.

**Request names.** The requests have Python names: `active_open`, `passive_open`, `send`,
`acknowledge`, `close`. An ignored request is logged with that name, such as
`ignored: active_open`.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `gof-problem` | `problem.five_requests` | The log and the state after five requests |
| `gof-solution` | `solution.five_requests` | The state at the start and after the open, then the same log |
| `gof` | `solution.both_logs` | The two logs side by side: they are the same |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/state/test_tcp_connection.py
uv run python -m dev.kaldiroglu.state gof-problem
uv run python -m dev.kaldiroglu.state gof-solution
uv run python -m dev.kaldiroglu.state gof
```
