*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Composite — GoF's graphics and equipment

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

GoF's own two examples. Both put the child operations on the Component: the transparent
side of GoF implementation issue 4 (declaring the child management operations), p. 167.
On p. 168 GoF write: "We have emphasized transparency over safety in this pattern." A
client never asks whether it holds a leaf or a composite. The price is that `add` on a
leaf is a call a type checker accepts, and it raises `TypeError` when it runs.

## The modules

| Module | What it shows |
|---|---|
| `graphics` | GoF Motivation (p. 163): a drawing editor's lines, rectangles and texts, and a picture |
| `equipment` | GoF Sample Code (pp. 170–171): `Equipment`, the two leaves and `CompositeEquipment` |
| `pc` | GoF Sample Code (p. 172): `Chassis`, `Cabinet` and `Bus`, and GoF's code that builds the PC |

## Graphics

![Graphics](uml/Composite%20-%20Graphics%20(GoF)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Graphic` | Component | An abstract base class: `draw`, and `add`, `remove` and `get_child`, which raise `TypeError` |
| `Line`, `Rectangle`, `Text` | Leaf | Each draws itself |
| `Picture` | Composite | `draw` passes the call to each child; the child operations work |

The sample drawing is a picture with a line, a text and a logo; the logo is a picture
with a rectangle and a line. One `draw` reaches all six graphics, and `Picture.draw` tests
no type.

## Equipment

![Equipment](uml/Composite%20-%20Equipment%20(GoF)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Equipment` | Component | `power`, `net_price`, `discount_price`; `add` and `remove` raise `TypeError` |
| `FloppyDisk`, `Card` | Leaf | Answer from their own figures |
| `CompositeEquipment` | Composite | Its own share plus the sum over its parts, written once |
| `Chassis`, `Cabinet`, `Bus` | Composite | Each gives only its own share |

GoF's `CreateIterator` is `__iter__` here: a leaf gives an empty iteration, as GoF's
`NullIterator` does (p. 170), so one walk covers leaves and composites. The PC is a cabinet
($90) holding a chassis ($210), which holds a bus ($75) with a token ring card ($120) and a
floppy disk ($35). The cabinet's net price is $530.00, its power 58 W, and its discount
price $463.50, because each node applies its own discount rate.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `gof-graphics` | `graphics.draw_the_tree` | The drawing, one leaf, and a refused `add` |
| `gof-equipment` | `pc.assemble_a_pc` | The PC as a tree, its roll-ups, and one card |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/composite/test_gof_graphics.py tests/composite/test_gof_equipment.py
uv run python -m dev.kaldiroglu.composite gof-graphics
uv run python -m dev.kaldiroglu.composite gof-equipment
```
