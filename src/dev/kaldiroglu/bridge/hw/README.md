*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Bridge — worked solutions to the homework

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Three problems, each with two families that change for different reasons. Try them before
you read them. Each module has a run and tests in `tests/bridge/test_homework.py`.

| Module | The two families | What the code settles |
|---|---|---|
| `statement_run` | documents and media | A medium can be a voice, so no primitive may be about paper |
| `payment_desk` | payment kinds and providers | Cash has no second step, and the abstraction must not ask |
| `route_planner` | route kinds and map providers | A change of provider touches no route kind |

## 1 · `statement_run`

![Statement run](uml/Bridge%20-%20Statement%20Run%20(Homework)%20-%20Class%20Diagram.png)

An invoice, an account statement and a dunning letter, rendered as HTML, as plain text and
as speech for a screen reader. `Medium` has five members: `heading`, `field`, `row`,
`total` and `output`. None of them is about a page, so `SpokenMedium` can answer all of
them: its output has no markup, no underlines and no line breaks. `Document.render` calls
the abstract `_body` and is written once. Three documents and three media are six classes,
not nine.

## 2 · `payment_desk`

![Payment desk](uml/Bridge%20-%20Payment%20Desk%20(Homework)%20-%20Class%20Diagram.png)

A one-off payment, an installment plan and a refund, over a bank, a wallet and a cash
drawer. A bank authorizes first and captures later; cash is in the drawer at once, so
`CashDrawer.authorize` returns an authorization that is already settled, and `capture`
still works. `PaymentProvider` has no member that returns a `bool`: a question such as
"can you hold money?" is "which provider are you?" in another form, and the abstraction
would branch on it.

`InstallmentPlan` splits 1000.00 into 333.34, 333.33 and 333.33 with `Decimal`, rounding
down and giving the remainder to the first installment, the same on every provider. A plan
of one installment raises `ValueError`. Three payment kinds and three providers are six
classes, not nine.

## 3 · `route_planner`

![Route planner](uml/Bridge%20-%20Route%20Planner%20(Homework)%20-%20Class%20Diagram.png)

The fastest, the cheapest and the step-free route, over the company's own maps and a
vendor's. `RoutePlanner.plan` tries the direct route and a route through each hub, and
keeps the one with the lowest score; each route kind only says how to score. The vendor
surveyed the steps: on its map the leg
from Uskudar to Levent is not step-free, so the step-free route goes through Sisli. No
route kind changed. A test reads the code of every route kind and finds no `InHouseMaps`
or `VendorMaps`. A leg the map does not know raises `ValueError`.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `hw-statement-run` | `statement_run.one_invoice_three_media` | One invoice on three media, and a dunning letter spoken |
| `hw-payment-desk` | `payment_desk.one_rule_three_providers` | One payment and one installment plan on three providers |
| `hw-route-planner` | `route_planner.change_provider` | Three route kinds on two map providers |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/bridge/test_homework.py
uv run python -m dev.kaldiroglu.bridge hw-statement-run
uv run python -m dev.kaldiroglu.bridge hw-payment-desk
uv run python -m dev.kaldiroglu.bridge hw-route-planner
```
