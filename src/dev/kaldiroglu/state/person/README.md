*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# State — a person who is happy or sad

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A person greets people differently when happy and when sad. The person passes each
greeting to the current emotional state.

![The person](uml/State%20-%20Person%20-%20Class%20Diagram.png)

## The module — `emotions.py`

| Class | GoF role | What it does |
|---|---|---|
| `Person` | Context | A dataclass with one public field, `emotional_state`. It passes `say_hello()` and `say_goodbye()` to it. |
| `EmotionalState` | State | A protocol with `say_hello()` and `say_goodbye()`. |
| `HappyState`, `SadState` | ConcreteState | The two greetings of each mood. |

**The caller changes the state.** The run sets `person.emotional_state = SadState()`. No
state changes it, and a greeting does not change it. So this example shows the shape of the
pattern without its transitions.

**The person holds a state; it is not one.** `Person` does not inherit from
`EmotionalState`. It has the same two methods, because it passes them on, so a structural
check such as `isinstance(person, EmotionalState)` would still be true. What makes the
person the context is that it holds a state and calls it.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/state/test_person.py
uv run python -m dev.kaldiroglu.state person
```
