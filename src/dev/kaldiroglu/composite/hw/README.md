*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Composite — the homework solutions

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Worked solutions for the three Composite homework problems.

## The modules

| Module | Homework | What it shows |
|---|---|---|
| `org_chart` | 1 | An org chart, and one person who reports to two managers |
| `expression` | 2 | `(3 + 4) * (10 - 2) / 4` as a tree of objects |
| `survey_form` | 3 | A survey form, with child management on the Component |

## Homework 1 — an org chart

![An org chart](uml/Composite%20-%20Org%20Chart%20(Homework)%20-%20Class%20Diagram.png)

`Employee` is the Component, `IndividualContributor` the Leaf and `Manager` the Composite.
A manager counts their own salary and the salaries of everyone below. The chart has 6
people and costs 670000. Then Cem, a designer under Ece, also reports to Deniz. Nothing
fails, but the tree is now a graph: `headcount` gives 7 and `total_cost` 750000, because
the walk meets Cem twice. `distinct_headcount` counts each object once and gives 6. `add`
refuses a cycle, because a cycle would make every walk run forever.

## Homework 2 — an expression tree

![An expression tree](uml/Composite%20-%20Expression%20(Homework)%20-%20Class%20Diagram.png)

`Expression` is the Component, `Number` the Leaf, and the four operations the Composites.
An operation has exactly two children, `left` and `right`: a Composite needs children that
are components, not a list. The sample expression has 9 nodes and the value 14.0.
`(56 / 4)` gives the same value with 3 nodes. Dividing by `(5 - 5)` raises
`ZeroDivisionError` with the text of the expression.

## Homework 3 — a survey form

![A survey form](uml/Composite%20-%20Survey%20Form%20(Homework)%20-%20Class%20Diagram.png)

`FormElement` is the Component, `Question` the Leaf and `Section` the Composite.
`validate()` joins the lists of its children, so a required question three levels down is
reported. `add` is on `FormElement`: the transparent side of GoF implementation issue 4
(declaring the child management operations), p. 167. A client never asks what it holds,
and the price is that `Question.add` raises `TypeError` when it runs, while a type checker
accepts the call.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `hw-org-chart` | `org_chart.two_managers` | The chart, its totals, and the totals after Cem is shared |
| `hw-expression` | `expression.evaluate_the_tree` | The expression, its value, and a division by zero |
| `hw-survey-form` | `survey_form.fill_in_the_form` | The form, 3 of 7 answered, and a refused `add` |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/composite/test_homework.py
uv run python -m dev.kaldiroglu.composite hw-org-chart
uv run python -m dev.kaldiroglu.composite hw-expression
uv run python -m dev.kaldiroglu.composite hw-survey-form
```
