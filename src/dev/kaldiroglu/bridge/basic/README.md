*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Bridge — the four roles, with no story

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The pattern with generic names, so that the roles and the count of classes can be seen
without a domain around them.

## The modules

| Module | What it shows |
|---|---|
| `problem` | The implementations are subclasses of the refinements |
| `pattern` | The Bridge: the abstraction holds an implementation |

## Without the pattern

![Without the pattern](uml/Bridge%20-%20Basic%20(Problem)%20-%20Class%20Diagram.png)

Two refinements and two implementations make four leaf classes, plus the two refinements:
six. A third implementation costs two more classes.

## The Bridge

![The Bridge](uml/Bridge%20-%20Basic%20-%20Class%20Diagram.png)

| Name | GoF role |
|---|---|
| `AnAbstraction` | Abstraction |
| `ASubAbstraction`, `AnotherSubAbstraction` | RefinedAbstraction |
| `AnAbstractionImplementation` | Implementor |
| `AConcreteImplementation1`, `AConcreteImplementation2` | ConcreteImplementor |

Two abstractions and two implementations are four classes, and they give four
combinations. At two by two the counts are equal; a third implementation costs one class
here and two in `problem`.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `basic-problem` | `problem.every_combination` | Every pair, one class each, and the count |
| `basic-solution` | `pattern.every_combination` | Every pair from four classes |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/bridge/test_shapes.py -k "m_plus_n or m_times_n or held or spelled or basic"
uv run python -m dev.kaldiroglu.bridge basic-problem
uv run python -m dev.kaldiroglu.bridge basic-solution
```
