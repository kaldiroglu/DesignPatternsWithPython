*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Bridge — a regulation over a system that already works

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A regulation requires a report in a fixed form. The company already has a reporting engine
with callers all over the company, and next year it will buy a second engine. The required
form becomes the Abstraction, and each engine becomes an Implementor.

![The retrofit](uml/Bridge%20-%20Retrofit%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `RegulatoryReport` | Abstraction | Holds a `VendorClient` in `engine`; `submit` is the one operation the regulation names |
| `QuarterlyReport`, `AuditedReport` | RefinedAbstraction | Each says what to ask for; `AuditedReport` marks every row |
| `VendorClient` | Implementor | A protocol in the vendor's own words: `open`, `pull`, `release` |
| `LegacyEngine`, `PurchasedEngine` | ConcreteImplementor | The engine the company has, and the one it will buy |

`LegacyEngine` keeps its own callers: `report_directly` works as before, and the engine
closes every session it opens. `VendorClient` has no `submit`: the two sides use different
words, and GoF Participants (p. 154) say "the two interfaces can be quite different".

Both sides are families, which is what makes this a Bridge and not an Adapter: two report
kinds and two engines are four classes. The second engine costs one class, and no report
changes. The engine can change on a report that exists: `report.engine = PurchasedEngine()`.

This example has no run. Its tests show it.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/bridge/test_retrofit.py
```
