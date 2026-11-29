*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Bridge — why the implementation does not belong in a subclass

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

`AType.do_it` prints. That is its promise, and every caller of `AType` may rely on it.
`ASubType` overrides `do_it` to store the text in `a_string_variable` instead.

![The override](uml/Bridge%20-%20Violation%20-%20Class%20Diagram.png)

A caller holding two `AType` objects calls `do_it` on each. One prints and one prints
nothing, and nothing tells the caller why. The only way to find out is to test the type.
There is a second broken promise: `a_string_variable` is `None` until `do_it` has run.

The fix is not a better override. It is to hold the implementation in an attribute, as
`bridge.basic.pattern` does.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `violation` | `override.broken_promise` | Two objects, one silent, and the `None` before `do_it` |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/bridge/test_violation.py
uv run python -m dev.kaldiroglu.bridge violation
```
