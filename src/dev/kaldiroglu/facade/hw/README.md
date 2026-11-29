*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Facade — the homework solutions

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Worked solutions for the three Facade homework problems. Each one is about a different
thing a facade can take over from its clients. Try them before you read them.

## The modules

| Module | Homework | What the facade holds | What the code shows |
|---|---|---|---|
| `checkout` | 1 | What to undo when a step fails | A declined payment releases the stock already reserved |
| `reporting` | 2 | A protocol, or nothing at all | A facade is judged by what its clients must name |
| `transcode` | 3 | The order of the calls | Six classes that work only in one order |

## Homework 1 — a checkout

![A checkout](uml/Facade%20-%20Checkout%20(Homework)%20-%20Class%20Diagram.png)

`CheckoutFacade.place_order` reserves the stock, takes the payment, books the shipment and
sends a receipt: one call across four subsystems. That is the easy half.

The exercise is partial failure. The stock is reserved, then the payment is declined.
Someone must put the stock back. If the facade does not, every caller must know how to
undo a reservation, which is the subsystem knowledge the facade is there to remove. So the
facade undoes the earlier steps, the latest first: a failed shipment refunds the charge,
then releases the stock, and no receipt goes out. This is a cost of the pattern: a facade
over several subsystems is responsible for work left half done.

`place_order` takes strings, a number and a `Decimal`, and returns one `OrderResult`. A
client that must put the outcome together from four subsystem answers has not been made
simpler.

## Homework 2 — two report facades

![Two report facades](uml/Facade%20-%20Reporting%20(Homework)%20-%20Class%20Diagram.png)

Both facades give the same bytes. Only one of them helps.

`LeakyReportFacade` wraps every subsystem call, which looks like progress. Its signatures
tell the truth: a caller still builds a `QueryPlan`, still holds a `ResultSetCursor`, and
still has to know that `advance()` comes before `current()`. It adds a layer and removes no
dependency.

`ReportFacade.monthly_report` takes strings and returns bytes. `ReportFacade()` builds its
own `QueryEngine` and `PdfRenderer` unless it is given others, so its caller names nothing
from the subsystem. A test reads the type hints of every public method of both classes and
finds subsystem types only in the leaky one.

## Homework 3 — a video converter

![A video converter](uml/Facade%20-%20Transcode%20(Homework)%20-%20Class%20Diagram.png)

`VideoConverter.convert` makes six calls: demux, decode the audio, decode the video,
scale, encode, mux. Each subsystem class is simple. The difficulty is that the calls work
only in that order, and nothing in the classes says so. None of them checks what ran
before it, so a wrong order raises no error. A client could not learn the
order from the subsystem itself, so it is the most useful thing the facade can hold.
`Pipeline` records each step, so a test can check the order.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `hw-checkout` | `checkout.three_orders` | Three orders, then what is left held, charged and sent |
| `hw-reporting` | `reporting.two_facades` | That both facades give the same bytes |
| `hw-transcode` | `transcode.one_call` | The six steps one call made, in order |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/facade/test_homework.py
uv run python -m dev.kaldiroglu.facade hw-checkout
uv run python -m dev.kaldiroglu.facade hw-reporting
uv run python -m dev.kaldiroglu.facade hw-transcode
```
