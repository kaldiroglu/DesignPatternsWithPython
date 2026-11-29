*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Bridge — shapes on two drawing devices

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A drawing editor has three shapes, a circle, a rectangle and a triangle, and two drawing
devices, MacOS and XWindows. XWindows has no call that draws an arc.

## The modules

| Module | What it shows |
|---|---|
| `problem` | The device is a subclass of the shape: one class for each pair |
| `solution` | The Bridge: a shape holds a `ShapeDrawer` |

## Without the pattern

![Without the pattern](uml/Bridge%20-%20Shapes%20(Problem)%20-%20Class%20Diagram.png)

`CircleMacOS` is a MacOS circle for as long as it lives: the device is its class. Three
kinds and two devices make six leaf classes, plus four abstract ones. A new device is one
class for each shape kind, and a new kind is one class for each device. In Python the class
of an object can be reassigned, but no design should rely on that; the code here never does
it.

## The Bridge

![The Bridge](uml/Bridge%20-%20Shapes%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Shape` | Abstraction | A dataclass that holds a `ShapeDrawer` in `drawer` |
| `Circle`, `Rectangle`, `Triangle` | RefinedAbstraction | Each builds its drawing from the drawer's primitives |
| `ShapeDrawer` | Implementor | A protocol: `draw_line`, `draw_arc`, `clear` |
| `MacOSDrawer`, `XWindowsDrawer` | ConcreteImplementor | Each device's calls |

`AbstractShapeDrawer` is a base class both drawers share: it records every call so that a
run can print it. It is not part of the pattern.

The drawer offers primitive operations, and no primitive names a shape; a test fails on the
day one does. GoF Participants (p. 154): "This interface doesn't have to correspond exactly
to Abstraction's interface; in fact the two interfaces can be quite different."

A circle on MacOS is one arc call. Moved to XWindows, the same circle object becomes 16
lines, because XWindows has no arc. GoF's Sample Code does the same for a rectangle on
Presentation Manager (p. 159). The triangle was added after both drawers, and neither
drawer changed.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `shape-problem` | `problem.every_shape` | Every shape on every device, and what this design cannot do |
| `shape-solution` | `solution.one_circle_two_devices` | One circle on two devices, then a rectangle and a triangle |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/bridge/test_shapes.py
uv run python -m dev.kaldiroglu.bridge shape-problem
uv run python -m dev.kaldiroglu.bridge shape-solution
```
