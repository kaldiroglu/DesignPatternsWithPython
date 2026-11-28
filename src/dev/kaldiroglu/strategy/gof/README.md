*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-27*

# Strategy — GoF's own example

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Design Patterns, pp. 315-316. A document editor must break a stream of text into lines,
and there is more than one algorithm for doing it.

![GoF's compositors](uml/Strategy%20-%20Compositor%20(GoF)%20-%20Class%20Diagram.png)

## The modules

| Module | What is in it |
|---|---|
| `common.py` | `Component`, `Layout`, and GoF's paragraph with its 26-column measure. Both designs use them. |
| `problem.py` | `Composition`, the document that breaks its own lines. |
| `solution.py` | The `Compositor` protocol, three compositors, and `Composition`, the Context. |

## Before the pattern — `problem.Composition`

A document that also does typesetting. GoF give three reasons not to write it this way,
and all three can be seen in the class:

- *"Clients get more complex if they include the line breaking code."* Most of the class
  is about laying out lines, and little of it is about being a document.
- *"Different algorithms will be appropriate at different times."* That sentence is the
  `quality` flag, and it is a branch every future algorithm must be added to.
- *"It's difficult to add new algorithms or vary existing ones."* A third algorithm is a
  third branch in a method that already works for two. The greedy pass is also written
  twice: the global algorithm needs it at any width, and `_first_fit` works only at the
  composition's own width.

## After it — `solution`

`Compositor` is the Strategy, a protocol: a `name`, and one method that is given the
components and the measure and answers where the lines break. `Composition` is the Context,
with GoF's own name for it. It is a dataclass that holds a `Compositor` and forwards to it,
and `document.compositor = TeXCompositor()` changes the algorithm on a document that already
exists.

| Class | GoF | What it does |
|---|---|---|
| `SimpleCompositor` | p. 316 | Fills each line until the next component does not fit. |
| `TeXCompositor` | p. 316 | Reads the whole paragraph, then lays it out to the narrowest measure that still fits in the same number of lines. |
| `ArrayCompositor` | p. 316 | A fixed number of components per row, for breaking icons into rows. |

`SimpleCompositor` and `TeXCompositor` share one private function, `_fill_lines`, the
greedy pass. In `problem.py` there was nowhere to share it, so it was written twice.

**`ArrayCompositor` is the one to look at closely.** It ignores the measure completely: six
to a row whatever they are, 33 wide in a 26-column measure, which neither text algorithm
would ever produce. A protocol designed around "fit text to a width" could not have held
it. Because it fits, we know that `Compositor` describes an algorithm, not one kind of
algorithm.

## The figures

Both designs lay out the same paragraph, GoF's own motivation sentence, in a 26-column
measure, and `tests/strategy/test_compositor.py` asserts every number:

| Claim | Figure |
|---|---|
| Greedy filling, four lines | worst gap 8 |
| Reading the paragraph first, four lines | worst gap 5 |
| `ArrayCompositor(6)`, first row | 33 wide, in a 26-column measure |

The width matters. At most measures the two text algorithms give the same lines, and 26 is
one where they do not. A demonstration that works on only one input is worth knowing about
before it goes on a slide.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/strategy/test_compositor.py

uv run python -m dev.kaldiroglu.strategy gof-layout     # common.show_layout: the shared types on their own
uv run python -m dev.kaldiroglu.strategy gof-problem    # problem.break_with_a_flag
uv run python -m dev.kaldiroglu.strategy gof-solution   # solution.break_with_three_compositors
uv run python -m dev.kaldiroglu.strategy gof            # both designs, side by side
```
