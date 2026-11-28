*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Iterator — the file system

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A `Directory` holds files, shortcuts, aliases and other directories, and gives out a
`DirectoryIterator` to list them. All the classes are in `storage.py`.

![The file system](uml/Iterator%20-%20File%20System%20-%20Class%20Diagram.png)

| Class | Participant |
|---|---|
| `Storage` | A protocol: what every element can do (`rename`, `save`, `delete`, `copy`, `move`) |
| `StorageElement` | The base class of every element: a `name` and a `parent` |
| `File`, `ShortCut`, `Alias` | Elements |
| `Directory` | Aggregate: `iter(directory)` creates the iterator |
| `DirectoryIterator` | ConcreteIterator: `__iter__` and `__next__` |
| `list_two_directories()` | Client, and the `filesystem` run |

Only the iterator reads the directory's list. `Directory._elements` is private, and
`DirectoryIterator` is in the same module so that it can read it. A test checks that a
directory has no public member that gives out a list.

Two things worth knowing:

- `DirectoryIterator` walks only the directory's own elements. A folder inside it is one
  element; the files inside it are not visited.
- `DirectoryIterator` keeps its position, the index of the next element, in its own field.
  Two walks of one directory do not disturb each other.

`copy()` returns a copy that is in no directory, and a directory's copy has its own copies
of the elements. `move(target)` takes the element out of its directory and sets its parent.
`print_list()` prints the directory's name and one line per element, and marks directories
with `dir`.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/iterator/test_file_system.py
uv run python -m dev.kaldiroglu.iterator filesystem
```
