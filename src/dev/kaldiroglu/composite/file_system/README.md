*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Composite — a file system

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A home directory `akin` holds `Dev`, which holds three files and `Reports`; `Reports`
holds a report and an alias to `Report.docx`. Six questions are asked of the whole tree,
and each is one call: its size, the size of `Reports` alone, how many elements it has, the
newest change anywhere, the biggest file, and everything over 40 KB at any depth. A
directory takes 256 bytes of its own, and a link 64.

## The modules

| Module | What it shows |
|---|---|
| `storage` | The `Storage` and `StorageContainer` protocols, and `StorageElement`, the base every element shares |
| `elements` | The leaves `File`, `Alias` and `ShortCut`, and the Composite `Directory` |
| `disk_report` | The client `DiskReport`, the sample tree, and the runs |

## The design

![A file system](uml/Composite%20-%20File%20System%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Storage` | Component | A protocol: `size`, `count`, `last_modified`, `largest`, `find`, `find_all`, `render`, and `rename`, `save`, `delete`, `copy`, `move` |
| `StorageContainer` | — | A protocol for child management: `add`, `remove`, `elements`, `walk` |
| `File`, `Alias`, `ShortCut` | Leaf | A file answers from its own size; a link is 64 bytes, not the size of its target |
| `Directory` | Composite | Answers for its whole subtree |
| `DiskReport` | Client | Holds a `Storage`, and tests no type |

- Child management is on `Directory` only: the safe side of GoF implementation issue 4
  (declaring the child management operations), p. 167. mypy refuses `add` on a `File`.
- Each element keeps its parent: GoF implementation issue 1 (explicit parent references),
  p. 166. `move` takes the element out of its old directory and into the new one in one
  call, and `path` is worked out from the parents.
- A directory keeps its size after working it out: GoF implementation issue 7 (caching to
  improve performance), p. 169. A change clears the kept size of each directory above it,
  and no other. After a file is added three levels down, exactly three sizes are worked
  out again: `Reports`, `Dev` and `akin`.
- A directory cannot hold itself or a directory above it, and a failed `move` changes
  nothing.
- `walk()` is a generator: it gives every element below a directory, depth first, with
  `yield from`. `elements` is a tuple.
- `DiskReport` works for a single file as well as for a whole tree. In the
  `file-system-disk-report` run, a smaller tree with no alias, it gives 167,816 bytes for
  the tree and 45,000 bytes for one file.

A link keeps its target after the target is deleted; nothing marks it as broken.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `file-system-six-questions` | `disk_report.six_questions` | The tree, and six answers |
| `file-system-disk-report` | `disk_report.disk_report_totals` | One client, a tree and a file |
| `file-system-cache` | `disk_report.cache` | 0 sizes worked out, then 3 |
| `file-system-move` | `disk_report.move` | The tree after `Report.docx` moves |
| `file-system-copy` | `disk_report.copy` | A deep copy of `Reports` |
| `file-system-walk` | `disk_report.walk` | Every element, depth first |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/composite/test_file_system.py
uv run python -m dev.kaldiroglu.composite file-system-six-questions
uv run python -m dev.kaldiroglu.composite file-system-cache
```
