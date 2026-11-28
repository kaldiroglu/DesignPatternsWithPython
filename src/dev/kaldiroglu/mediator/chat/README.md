*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Mediator — a team chat and its private messages

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main Mediator example. A team chat has messages to everyone and private messages.
Elif, Burak, Mert and Selin are on the team, and Can joins later. The promise of the
story: a private message is seen only by the person it is sent to.

## The modules

| Module | What is in it |
|---|---|
| `common.py` | `listed()`, which prints a list as `[Burak, Mert, Can]`. |
| `direct.py` | Stage one: `Member`, which holds every other member, and `team_of_four()`. |
| `directory.py` | Stage two: `Directory`, one shared list of members, and a `Member` that applies the rules. |
| `bus.py` | Stage three: `Message`, the `Client` protocol, `ChatClient`, `GuestClient` and `MessageBus`. |
| `solution.py` | The pattern: `ChatRoom`, the `Participant` protocol, `Member` and `Guest`. |

![The designs without the pattern](uml/Mediator%20-%20Chat%20(Problem)%20-%20Class%20Diagram.png)

## The designs without the pattern

| Stage | Module | What it gets right | What it costs |
|---|---|---|---|
| one | `direct.py` | Messages go straight to their receiver. | Every member holds every other: 4 members, 12 references. |
| two | `directory.py` | One shared list; a new member is added once. | Every sender applies the rules itself. |
| three | `bus.py` | No client knows another. | The bus delivers everything to everyone; each client decides what to show. |

**Stage one.** Each member keeps a list of the others, and `meet` adds both members to
each other's list. `team_of_four()` lets every two of the four meet, with
`itertools.combinations`. Can joins later and only Elif is told, so Burak's message never
reaches him.

**Stage two.** The members share a `Directory`. A member sends to the others itself, so
the rules are in the sending code: `say` and `whisper` each check that the receiver has not
blocked the sender. `Directory` has no rule at all.

**Where stage three fails.** Elif sends Mert a private message. The bus delivers it to
Burak, Mert and Can. The team's own clients hide it unless it is for them. But the guest
client, written later by another team, shows it: Can reads Elif's private message to Mert.
`Message` is a frozen dataclass, and its `to` is `None` for a message to everyone.

## The pattern — `solution.py`

![The pattern](uml/Mediator%20-%20Chat%20(Solution)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `ChatRoom` | Mediator | Decides who receives each message: everyone, one person, nobody who blocked the sender |
| `Participant` | Colleague | A protocol: a `name` and `receive(sender, text)` |
| `Member`, `Guest` | ConcreteColleague | Talk only to the room |

In the room, the same private message is delivered to Mert only. The guest checks nothing,
and still shows nothing it should not, because it receives only what the room sends.

**The participants do not inherit.** `Participant` is a `typing.Protocol`, marked
`@runtime_checkable`. `Member` and `Guest` only have its members, and the tests check them
with `isinstance`. A member holds the room and no other participant.

**One room, no base class.** GoF implementation issue 1 (omitting the abstract Mediator
class) says an abstract mediator is not needed when the colleagues work with only one
mediator. So `ChatRoom` is one class.

**The room keeps the rules in plain data.** The participants are a `dict` by name, so a
private message finds its receiver in one step. The blocks are a `defaultdict` of sets.
`deliveries` is a property that returns a tuple, so a caller cannot change the list of
deliveries.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `chat-problem-direct` | `direct.stage_one` | 12 references, the private message, and the message Can missed |
| `chat-problem-directory` | `directory.stage_two` | One directory of three members, and the block applied by the sender |
| `chat-problem-bus` | `bus.stage_three` | Delivered to three clients, and the guest shows the private message |
| `chat-room` | `solution.chat_room` | What every participant has after the private message and after the block |
| `chat-references` | `solution.references` | Stage one: 4 members hold 12 references to each other |
| `chat-two-ways` | `solution.two_ways` | The same private message through the bus and through the room |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/mediator/test_chat_problem.py tests/mediator/test_chat_solution.py

# the designs without the pattern, one stage at a time
uv run python -m dev.kaldiroglu.mediator chat-problem-direct
uv run python -m dev.kaldiroglu.mediator chat-problem-directory
uv run python -m dev.kaldiroglu.mediator chat-problem-bus

# the pattern, one run per slide
uv run python -m dev.kaldiroglu.mediator chat-room
uv run python -m dev.kaldiroglu.mediator chat-references
uv run python -m dev.kaldiroglu.mediator chat-two-ways
```
