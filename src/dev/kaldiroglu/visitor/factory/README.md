*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Visitor — a health check in a company

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A company's employees (engineers, secretaries, managers, directors) and its boss get a
health check. `HealthVisitor` checks everyone who has worked more than five years, every
manager's psychological state, and the boss if the boss is over fifty.

![The health check](uml/Visitor%20-%20Factory%20-%20Class%20Diagram.png)

Everything is in `company.py`.

| Name | Role |
|---|---|
| `Visitor` | Visitor: `visit_employee` and `visit_boss` |
| `HealthVisitor` | ConcreteVisitor |
| `Employee` and its subclasses, `Boss` | ConcreteElement |
| `Company` | ObjectStructure: sends the visitor to every employee |
| `hire` | HR: one of ten employees, chosen at random |

Two things to see:

- `Boss` is not an `Employee`. A visitor can visit classes that have no common parent.
- There is one `visit_employee` for five classes, so `HealthVisitor` tests
  `isinstance(employee, Manager)` inside it.

`Employee` is a dataclass whose attributes can all be set from outside. A manager's
`department` is where the manager works; the department managed is kept for the class's
own use. A salary is a property: the years times 500, plus 3000 for a manager, and a
director adds 3000 again and the bonus.

`hire` picks employees with `random.randrange`, so the output changes from run to run. The
tests fix the choices.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/visitor/test_health_visitor.py
uv run python -m dev.kaldiroglu.visitor factory
```
