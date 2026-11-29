*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Composite — shapes on a canvas

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A display is a canvas with a red circle, a blue circle, a black ellipse and a logo. The
logo is a canvas with a triangle and a rectangle. Draw, erase, paint and count the shapes:
each is one call to the display.

## The design

![Shapes on a canvas](uml/Composite%20-%20Shapes%20on%20a%20Canvas%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Graphic` | Component | A protocol: `draw`, `erase`, `paint`, `shape_count` |
| `CompositeGraphic` | — | A protocol for child management: `add_graphic`, `remove_graphic`, `graphics`, `list_graphic` |
| `Circle`, `Ellipse`, `Triangle`, `Rectangle` | Leaf | Each sets its noun; `GraphicObject` does the rest |
| `Canvas` | Composite | Passes each call to its graphics, and counts their shapes |

Child management is on `Canvas` only: the safe side of GoF implementation issue 4
(declaring the child management operations), p. 167. `Graphic` has no `add_graphic`, so
mypy refuses `Circle("c", "Red").add_graphic(...)`. The price is that code which builds a
tree must hold a `Canvas`, not a `Graphic`. `graphics` gives a tuple, so a caller cannot
change the canvas through it.

The display holds five shapes; the logo holds two of them.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `graphic-draw` | `shapes.draw` | The listing of the display, then the drawing |
| `graphic-shape-count` | `shapes.shape_count` | 5, 2 and 1 |
| `graphic-safety` | `shapes.safety` | The drawing, and the call a type checker refuses |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/composite/test_graphic.py
uv run python -m dev.kaldiroglu.composite graphic-draw
uv run python -m dev.kaldiroglu.composite graphic-shape-count
```
