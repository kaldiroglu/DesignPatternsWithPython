*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Decorator — GoF's text view and GoF's streams

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

GoF's own two examples, each written twice: by subclassing and by decorating. Both designs
of each example give the same output, so the difference is in the design alone.

## Where the examples are in the book

| Section of the Decorator chapter | Page |
|---|---|
| Intent, Also Known As, Motivation (the text view) | 175–177 |
| Applicability, Structure, Participants | 177 |
| Collaborations, Consequences 1 to 4 | 178 |
| Implementation issues 1 to 3 | 179 |
| Implementation issue 4 (changing the skin of an object versus changing its guts) | 179–180 |
| Sample Code (`VisualComponent`, `Decorator`, `BorderDecorator`) | 180–182 |
| Known Uses (the streams, based on ET++) | 182–184 |
| Related Patterns | 184 |

## The modules

| Module | What it shows |
|---|---|
| `canvas` | A grid of characters both text views draw on, and the text they draw |
| `visual_problem` | The text view by subclassing: four subclasses for two embellishments |
| `visual_solution` | The text view by decorating: a border and a scrollbar decorator |
| `skin_and_guts` | GoF implementation issue 4 on the border: a `match`, then a strategy |
| `stream_common` | The `Stream` base class, and compressing and 7-bit folding |
| `stream_problem` | The streams by subclassing: six classes |
| `stream_solution` | The streams by decorating: a compressing and a 7-bit decorator |
| `both` | The two examples, one after the other |

## The text view, from the Motivation

![Without the pattern](uml/Decorator%20-%20Text%20View%20(GoF%20Problem)%20-%20Class%20Diagram.png)

Two embellishments need four subclasses, because the border and the scrollbar in the other
order draw another picture. The scrollbar drawing is written in two of them, and
`ScrolledBorderedTextView` inherits it. With three embellishments every combination in every
order is 16 classes: eleven more.

![The Decorator](uml/Decorator%20-%20Text%20View%20(GoF)%20-%20Class%20Diagram.png)

`VisualComponent` is the Component, a protocol that holds no data: GoF implementation
issue 3 (keeping Component classes lightweight), p. 179. `TextView` is the ConcreteComponent,
`Decorator` holds a component and forwards to it, and `BorderDecorator` and
`ScrollDecorator` are the ConcreteDecorators. The same two decorators in two orders draw
both pictures, and a border twice is one more line: GoF consequence 1 (more flexibility
than static inheritance), p. 178.

## The skin and the guts

![Skin and guts](uml/Decorator%20-%20Skin%20and%20Guts%20(GoF)%20-%20Class%20Diagram.png)

GoF implementation issue 4 (changing the skin of an object versus changing its guts),
pp. 179–180. A decorator changes the skin: the text view does not know about its border. How
the border is drawn is a decision inside the decorator. `SwitchingBorderDecorator` makes it
with a `match` on `Style`, so a fourth style edits it. `StyledBorderDecorator` holds a
`BorderStyle` strategy, so a fourth style is a new class. GoF add, on p. 179, that strategies
are a better choice "where the Component class is intrinsically heavyweight".

## The streams, from Known Uses

![Without the pattern](uml/Decorator%20-%20Stream%20(GoF%20Problem)%20-%20Class%20Diagram.png)

Two destinations and two transformations take six classes.
`CompressingSocketStream` repeats the body of `CompressingFileStream` under another base
class, and `CompressingASCII7FileStream` writes both steps again.

![The Decorator](uml/Decorator%20-%20Stream%20(GoF)%20-%20Class%20Diagram.png)

A `StreamDecorator` has a buffer of its own. When it fills, the decorator transforms it and
passes it to the stream it wraps. `close` flushes its own buffer and then closes the
stream it wraps, or the last block is lost. The chain is built as GoF's client builds it on
p. 184, `CompressingStream(ASCII7Stream(FileStream()))`; given `12` and `" aaa café"`, it
writes `12 3a cafe`. The two decorators in
the other order write other bytes: folding "aä" to "aa" makes a run that compression uses
only when it runs after the folding.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `gof-visual-problem` | `visual_problem.one_subclass_per_combination` | The four subclasses' pictures |
| `gof-visual` | `visual_solution.two_decorators` | Three chains, three pictures |
| `gof-visual-both` | `visual_solution.both_designs` | The text view both ways |
| `gof-stream-problem` | `stream_problem.one_subclass_per_pair` | The subclasses' bytes |
| `gof-stream` | `stream_solution.two_decorators_over_any_destination` | Three chains' bytes |
| `gof-stream-sample-code` | `stream_solution.client_chain` | GoF's chain: `12 3a cafe` |
| `gof-stream-both` | `stream_solution.both_designs` | The streams both ways |
| `gof` | `both.both_examples` | Both examples, both ways |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/decorator/test_gof_visual.py tests/decorator/test_skin_and_guts.py tests/decorator/test_gof_stream.py
uv run python -m dev.kaldiroglu.decorator gof-visual
uv run python -m dev.kaldiroglu.decorator gof-stream-sample-code
```
