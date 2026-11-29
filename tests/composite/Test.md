*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Tests — Composite

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

162 pytest tests in ten test modules, in one flat folder. They check every figure and every
printed line of the Composite examples: the bill of materials without the pattern and with
it, GoF's graphics and equipment, shapes on a canvas, the file system, the homework, what a
type checker says about `add` on a leaf, what each run prints, and that the runner starts
every run.

All 162 are **unit tests**: no network, and no file written outside pytest's temporary
folders. Five of them run mypy on a small module that each one writes, and twenty-seven
start the runner in a separate Python process, as a trainer does in class. The folder
runs in about a second and a half.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_bom_problem.py` | 12 | Without the pattern the totals are right: $396.00, 5950 g and 80 parts at the top, and right at the hub, the wheel and the frame. A walk takes any object, and a string is refused only when it runs. Each of the three walks tests the type twice and visits `sub_assemblies` once, counted in its code. 32 spokes are 32 entries, so a walk visits 85; the two wheels are two objects, and a change to one misses the other ($397.60); a `Service` makes each walk raise `ValueError`. What the five problem runs print. |
| `test_bom_comparison.py` | 4 | Both designs give the same three totals; the Composite walks 13 lines where the naive design walks 85; only the Composite holds one wheel object, on one line with quantity 2; 36 spokes give $399.20 at once in the Composite, and $397.60 in the naive design until the second wheel is changed too. |
| `test_bom_solution.py` | 34 | Roll-ups at four levels, and an empty assembly; one wheel object on one line with quantity 2, and a line's extended figures; a shared wheel knows both its parents; a duplicate line and a cycle refused; `remove`; one walk over parts and assemblies; the tree printer; child management on `Assembly` only. The kept totals: worked out once, and cleared through every ancestor and every parent. A `Service` at $14.00, 0 g and 0 parts, taken in by the frame, the bicycle and the clients with no edit, and on the hub counted twice. `shipping_estimate`, `lines_walked` and the roll-up report call no `isinstance`. What the seven solution runs print. |
| `test_gof_graphics.py` | 7 | A leaf and a picture are both graphics; pictures nest; `children` is empty on a leaf; `remove`; a leaf raises `TypeError` for `add`, `remove` and `get_child`; a walk of 6 nodes with no type test, and `Picture.draw` calls no `isinstance`. What the run prints. |
| `test_gof_equipment.py` | 9 | A leaf's own figures; net price $195, $440 and $530 up the tree; power 18, 58 and 58 W; discount price $181.50, $391.50 and $463.50, each node with its own rate; an added card and a removed floppy reach every ancestor; a leaf refuses `add` and `remove`; a walk of 5 nodes, and the tree printer calls no `isinstance`. What the run prints. |
| `test_graphic.py` | 10 | A shape counts 1 and the display 5; a canvas three levels deep; one draw reaches five shapes; the listing recurses; `add_graphic` is on `CompositeGraphic` only; `graphics` is a tuple; `remove_graphic`. What the three runs print. |
| `test_file_system.py` | 32 | Sizes of a file and of each directory; a deep, detached copy; `move` in one call, for a file and for a directory; `delete`; `render` calls no `isinstance`; the walk; a link's own 64 bytes; count, newest change, largest, `find` and `find_all` at any depth. `DiskReport` answers for a tree and for one file, names no element class in its hints, and has no `isinstance` and no loop. The kept size: 0 recomputations for three calls, and exactly 3 after a change three levels down. A directory refuses itself and its ancestors, and a failed move changes nothing; `add` takes the child from its old parent; a link keeps a deleted target. What the six runs print. |
| `test_homework.py` | 20 | The expression: 14.0, its text, 9 nodes, a sub-expression replaced by a number, two fields, and division by zero. The org chart: 6 people and 670000; a manager alone; Cem under two managers counted 7 times by `headcount` and 6 by `distinct_headcount`, at 750000; a cycle refused; `Employee` has no `add`. The survey form: 5 questions and 3 answers; 2 problems, one three levels down; an answered form; `add` on the Component, and a `TypeError` on a question; a section refuses itself; the rendering. What the three runs print. |
| `test_child_management.py` | 5 | mypy refuses `add` on a `Part` and on a `File`, and `add_graphic` on a `Circle`, word for word. It accepts `add` on a `Question`, a `Text` and a `Card`, which fail only when they run. |
| `test_runner.py` | 29 | With no name, the runner lists all 26 runs. Each of the 26 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. There are 26 runs, each a different function. |
| **Total** | **162** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results. Each reads code
with `printed.tidy_code_of`, which leaves out comments and docstrings.

- `test_the_same_walk_is_written_three_times` counts, in each of the three naive walks, two
  `isinstance(node,` tests and one visit of `sub_assemblies`.
- `test_the_clients_never_test_a_type` proves that `shipping_estimate`, `lines_walked` and
  the roll-up report in `product_catalog` have no `isinstance(` call.
- `test_rendering_asks_nothing_about_types` proves that `Directory.render` has no
  `isinstance(` call.
- `test_the_client_tests_no_type_and_writes_no_loop` proves that `DiskReport` has no
  `isinstance(` call and no `for ` loop.
- `test_a_walk_needs_no_concrete_type` proves that `Picture.draw` has no `isinstance(` call.
- `test_any_equipment_can_be_walked` proves that the equipment tree printer, `pc._tree_lines`,
  has no `isinstance(` call.

On 2026-11-29 each "has no" test was tried against a changed copy of its module, and each
failed as it should, alone in the folder: `shipping_estimate` and the roll-up report were
each given the lines `if isinstance(component, Part): pass`; `Directory.render` the lines
`if isinstance(self, Directory): pass`; `DiskReport.total_bytes` the lines
`if isinstance(self.root, Directory): pass`, and in a second try `for _ in (): pass`;
`Picture.draw` the lines `if isinstance(self, Picture): pass`; and `pc._tree_lines` the
lines `if isinstance(equipment, CompositeEquipment): pass`. Each file was then put back and
compared with `cmp`.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each run test
  compares the whole list.
- **The type checker as a witness.** `test_child_management.py` follows the Visitor tests:
  it writes a small module into pytest's temporary folder, runs `mypy.api` on it with
  `MYPYPATH` set to `src/`, and compares the error messages. One mypy cache serves the
  module, so the five checks after the first reuse it.
- **Protocols, not names.** Whether an object is a `Graphic`, a `CompositeGraphic`, a
  `StorageContainer` or an `Employee` is checked with `isinstance` against protocols marked
  `@runtime_checkable`, and the members of a protocol with `typing.get_protocol_members`.
- **Counted, not restated.** The 13 lines a Composite walk visits and the $399.20 the
  bicycle should cost after the change are worked out by the code that prints them, and
  the kept-size test counts recomputations with `Directory.recomputations`, which each test
  sets to 0 first.

## Run it with

```bash
cd "Design Patterns with Python"

# all 162
uv run pytest tests/composite

# one example
uv run pytest tests/composite/test_file_system.py

# the type checker on add
uv run pytest tests/composite/test_child_management.py

# the runner
uv run pytest tests/composite/test_runner.py
```
