*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Interpreter — a rule language for a shop

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Interpreter is taught as a short section of the Visitor course, not on its own. Design
Patterns, pp. 243–255.

A shop writes its discount rules in a small language: "category is books and price below
50", joined with `and`, `or` and `not`. Each grammar rule is one class, and a rule is a
tree of these objects: a Composite. Each class interprets its own part against a product.

![The rule classes](uml/Visitor%20-%20Interpreter%20Rules%20-%20Class%20Diagram.png)

Everything is in `rules.py`.

| Name | GoF role | What it does |
|---|---|---|
| `Rule` | AbstractExpression | `interpret(product)`, and `str()` gives the rule as it is written |
| `CategoryIs`, `PriceBelow` | TerminalExpression | Test one fact about the product |
| `And`, `Or`, `Not` | NonterminalExpression | Combine other rules |
| `Product` | Context | What the rules are interpreted against |
| `four_products` | Client | Builds the tree and interprets it |

The five rule classes are frozen dataclasses, so two rules with the same parts are equal.
`Rule` also defines three operators, so a rule can be written with them:
`CategoryIs("books") & PriceBelow(50)` is `And(CategoryIs("books"), PriceBelow(50))`, `|`
is `Or` and `~` is `Not`. The operators build the same tree, so the rule prints and
interprets the same. The run builds the tree with the class names, as the slides show it.

The tree is built by the client. Turning the text of a rule into a tree is parsing, which
the pattern does not cover: GoF Interpreter implementation issue 1 (creating the abstract
syntax tree). The operations are inside the rule classes. With more operations, GoF
suggest visitors: GoF Interpreter implementation issue 2 (defining the Interpret
operation). The homework `hw/expression.py` is a tree of the same kind, with an evaluator
written as a visitor.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/visitor/test_rules.py
uv run python -m dev.kaldiroglu.visitor interpreter
```
