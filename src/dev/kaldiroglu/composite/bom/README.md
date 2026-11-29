*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Composite — a bill of materials for a city bicycle

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main example. A bicycle maker keeps a bill of materials: a bicycle is a frame, two
wheels and a saddle; a wheel is a rim, 32 spokes, a hub, a tire and a tube; a hub is an
axle and two bearings. The business asks the same questions of every level: what does it
cost, what does it weigh, and how many purchased parts are in it.

## The modules

| Module | What it shows |
|---|---|
| `domain` | `Money`, the part and assembly figures, and the shipping rate |
| `problem` | Without the pattern: `Part` and `Assembly` with no common type, and three walks |
| `naive_catalog` | The bicycle built in that design, and the runs that show its cost |
| `solution` | The Component `BomComponent`, the line `BomLine`, and the leaves `Part` and `Service` |
| `assembly` | The Composite `Assembly`: child management, kept roll-ups, parents |
| `product_catalog` | The bicycle built as a Composite, two clients, and the runs |

## Without the pattern

![Without the pattern](uml/Composite%20-%20Bill%20of%20Materials%20(Problem)%20-%20Class%20Diagram.png)

`Assembly` keeps two lists, `parts` and `sub_assemblies`. The totals are right: $396.00,
5950 g and 80 parts. But each walk (`naive_total_cost`, `naive_part_count`,
`naive_total_weight_grams`) tests the type and visits both lists, so the same walk is
written three times. There is no place for a quantity, so 32 spokes are 32 entries and the
two wheels are two objects: a walk visits 85 list entries, where the Composite visits 13.
A change to one wheel does not reach the other: the bicycle costs $397.60 instead of
$399.20. A subcontracted `Service` fits in no list, and each walk raises `ValueError`.

## The Composite

![The Composite](uml/Composite%20-%20Bill%20of%20Materials%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `BomComponent` | Component | An abstract base class: `total_cost`, `total_weight_grams`, `part_count`, `lines`, `to_tree()` |
| `Part`, `Service` | Leaf | Answer from their own figures; a service has a fee, 0 g and 0 parts |
| `Assembly` | Composite | Its own share plus the sum over its lines |
| `shipping_estimate`, `lines_walked` | Client | Written for `BomComponent`; they test no type |

- The quantity is on the line. `BomLine` holds a component and a quantity, so the bicycle
  holds one wheel object on one line with quantity 2: GoF implementation issue 2 (sharing
  components), p. 166.
- Child management is on `Assembly` only: the safe side of GoF implementation issue 4
  (declaring the child management operations), p. 167. mypy refuses `spoke.add(hub)`.
- Each roll-up is kept, and a change clears it in the assembly and in every assembly above,
  through `parents`: GoF implementation issue 7 (caching to improve performance), p. 169,
  and issue 1 (explicit parent references), p. 166. An assembly keeps a list of parents,
  because a shared wheel has more than one.
- `add` refuses a component that is already a line, and a component that would make the
  structure contain itself.
- A component can be walked: `for line in assembly` gives its lines, and a part gives none.

36 spokes per wheel is one call, `wheel.change_quantity(spoke, 36)`, and the bicycle then
costs $399.20 and weighs 5990 g. Powder coating, a `Service`, adds $14.00 and changes no
client: the bicycle costs $413.20, and the shipping estimate is still $29.40.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `bom-problem-right-answers` | `naive_catalog.right_answers` | $396.00, 5950 g and 80 parts |
| `bom-problem-repeated-walks` | `naive_catalog.repeated_walks` | The three walks, by name |
| `bom-problem-list-entries` | `naive_catalog.list_entries_walked` | 85 list entries, against 13 |
| `bom-problem-wheel-drift` | `naive_catalog.wheel_drift` | Two wheels that drift apart |
| `bom-problem-new-item` | `naive_catalog.new_item` | A service, and the walk that refuses it |
| `bom-product-structure` | `product_catalog.product_structure` | The bicycle as a tree |
| `bom-roll-ups` | `product_catalog.roll_ups` | Three figures at four levels |
| `bom-sharing` | `product_catalog.sharing` | One wheel object, quantity 2 |
| `bom-engineering-change` | `product_catalog.engineering_change` | 36 spokes, and the new totals |
| `bom-shipping-estimate` | `product_catalog.shipping_for_any_component` | $29.40 for the bicycle, $4.90 for a spoke |
| `bom-new-item` | `product_catalog.new_item` | Powder coating, and no client edited |
| `bom-acyclic` | `product_catalog.acyclic` | A cycle refused |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/composite/test_bom_problem.py tests/composite/test_bom_solution.py tests/composite/test_bom_comparison.py
uv run python -m dev.kaldiroglu.composite bom-problem-wheel-drift
uv run python -m dev.kaldiroglu.composite bom-roll-ups
```
