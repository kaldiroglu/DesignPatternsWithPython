*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Flyweight — market data

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A trading application takes in a market data feed: many millions of price ticks a day.
Each tick has its own prices, volume and time. Each tick is also about an instrument, with
a symbol, an exchange, a currency, an ISIN, a sector, a company name, a tick size and a lot
size. The description of AAPL is the same on every AAPL tick.

## The modules

| Module | What it holds |
|---|---|
| `problem` | `Wire`, a `Quote` with thirteen attributes, and `FeedHandler` |
| `solution` | The Flyweight: `Instrument`, `InstrumentRegistry`, a `Quote` with six attributes, and `FeedHandler` |

![Market data](uml/Flyweight%20-%20Market%20Data%20-%20Class%20Diagram.png)

## Without the pattern

`problem.Quote` carries the whole description of its instrument: thirteen attributes, eight
of them about the instrument and not about the tick. The run takes in 25,000 ticks for each
of four instruments, and keeps 100,000 symbol objects.

Written with string literals, the problem would not show. A literal is one constant of the
code that holds it, so a loop that passes `"AAPL"` passes the same object each time, and a
toy example saves the memory by accident. A real feed receives bytes, and decoding bytes
makes a new string every time. `Wire.decode` does that, and counts it: 600,000 strings
decoded for 100,000 ticks.

## With the pattern

| GoF role | Class |
|---|---|
| ConcreteFlyweight | `Instrument` |
| FlyweightFactory | `InstrumentRegistry` |
| Client | `FeedHandler`, and the `Quote`s it keeps |

- `Instrument` is a frozen dataclass with the ten attributes of the description, and it is
  compared by identity (`eq=False`). Only the registry creates one.
- `InstrumentRegistry.define` creates the instrument for a symbol and an exchange, or
  returns the one already defined. A second definition that differs, such as a corrected
  sector, raises `ValueError`: returning the first one would drop the correction without a
  word, and changing it would change it under every quote that holds it.
- `define` looks up and inserts under one `threading.Lock`, so eight threads that define
  AAPL at the same moment get one instrument.
- `get(symbol, exchange)` is the fast path, and returns `None` for a symbol nobody
  defined.
- `solution.Quote` has six attributes: the instrument, the three prices, the volume and
  the time.

The same 100,000 ticks keep 4 symbol objects, one for each instrument.

Three things to keep in mind with this design: the intrinsic state must not change, `is`
is right only while every instrument comes from the registry, and a registry for
instruments that are listed and removed all day needs a way to drop the old ones.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `quote-problem` | `problem.a_morning_of_ticks` | 100,000 quotes, 4 instruments, 100,000 symbol objects, 600,000 strings decoded |
| `quote` | `solution.a_morning_of_ticks` | The same 100,000 quotes, 4 instruments, 4 symbol objects |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/flyweight/test_quote.py
uv run python -m dev.kaldiroglu.flyweight quote-problem
uv run python -m dev.kaldiroglu.flyweight quote
```
