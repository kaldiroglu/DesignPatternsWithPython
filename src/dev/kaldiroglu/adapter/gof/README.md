*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Adapter — GoF's drawing editor

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

GoF's own example (Design Patterns, pp. 139-150). A drawing editor works with every
graphic through one protocol, `Shape`: it asks a shape for its bounding box, for a
manipulator, and whether it is empty. Lines are easy to write as shapes. Text is hard, but
a `TextView` already displays and edits text. Its operations do not match `Shape`, and it
must not change.

| | Operations |
|---|---|
| `Shape` | `bounding_box()`, `create_manipulator()`, `is_empty()` |
| `TextView` | `get_origin()`, `get_extent()`, `is_empty()` |

`TextShape` is the adapter. The editor accepts it as a `Shape`, and it uses a `TextView`
inside.

![The drawing editor](uml/Adapter%20-%20Drawing%20Editor%20(GoF)%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Shape` | Target | A protocol: what the editor knows how to use |
| `drawing_editor` | Client | The run: it shows every shape through `Shape` and never sees a `TextView` |
| `TextView` | Adaptee | A class that already works, with operations that do not fit |
| `object_adapter.TextShape` | Adapter | Holds a `TextView` and translates each call |
| `class_adapter.TextShape` | Adapter | Inherits from `TextView` and from `Shape` |

The other names in `common` come from GoF's sample code: `Manipulator` and its
`TextManipulator` and `LineManipulator`, which `create_manipulator` returns, a `LineShape`
that needs no adapter, and the frozen values `Point` and `BoundingBox`. GoF's
`BoundingBox` returns two corners through two reference arguments; here
`bounding_box()` returns one `BoundingBox`.

## How the adaptation works

`Shape` asks for a box. `TextView` has no box; it has an origin and an extent. The adapter
makes the box from those two. That is the adaptation:

```
origin = (10, 10), extent = (100, 20)  ->  box from (10, 10) to (110, 30)
```

`create_manipulator` is an operation that `TextView` does not have at all, so the adapter
adds it: it returns a `TextManipulator`. GoF calls this a factory method. `is_empty` has the
same name on both sides: the object adapter passes the call on, and the class adapter
inherits it.

## Two forms of the adapter

**The object adapter holds the adaptee.** `object_adapter.TextShape` keeps a `TextView` in
an attribute and calls it. It can wrap any `TextView`, or an object of any subclass of it.

**The class adapter inherits the adaptee.** `class_adapter.TextShape` has two base
classes, `TextView` and then `Shape`, as GoF's C++ version does:
`class TextShape : public Shape, private TextView`. It has no adaptee attribute. The order
of the bases matters: `TextView` comes first, so its `is_empty` comes before the empty
`is_empty` of the protocol. A test makes a class with the bases the other way round, and
its `is_empty` returns `None`.

Both forms give the same bounding box for the same text view.

## The pluggable shape adapter

![The pluggable shape adapter](uml/Adapter%20-%20Drawing%20Editor%20(GoF%20Pluggable)%20-%20Class%20Diagram.png)

`pluggable.PluggableShapeAdapter` is GoF implementation issue 2 (pluggable adapters),
technique (c) (parameterized adapters). It takes one function for `bounding_box` and one
for `is_empty`, so one class shows a `TextView` and a `Circle` as shapes. The circle knows
nothing of shapes or boxes, and the adapter's code names neither adaptee.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `gof-demo` | `editor.drawing_editor` | A line, two text views behind the object adapter and one behind the class adapter |
| `gof-pluggable` | `pluggable.two_adaptees` | A text view and a circle behind one pluggable adapter class |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/adapter/test_drawing_editor.py
uv run python -m dev.kaldiroglu.adapter gof-demo
uv run python -m dev.kaldiroglu.adapter gof-pluggable
```
