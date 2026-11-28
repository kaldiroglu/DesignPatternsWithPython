*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Iterator — what happens when the collection changes during a walk

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

GoF implementation issue 3 (how robust is the iterator?): an iterator must decide what
happens if the collection changes while it walks. It can fail, ignore the change, or see
it, and the caller must know which. Python's built-in collections use more than one answer,
and the collection decides which one applies. Two lists written here, `FailFastList` and
`CopyOnWriteList`, show the other answers.

Each walk reads A, B and C, and the collection changes after A.

| What the walk does | Collection | What happens |
|---|---|---|
| Fails | `dict`, `FailFastList` | The next step raises `RuntimeError` |
| Ignores the change | `CopyOnWriteList`, a copy of a `list` | It walks the elements it started with: A, B, C |
| Sees the change, and never fails | `list` | The walk reads by index, so it sees D: A, B, C, D |
| Replacing an element | `list`, `dict` | Not a change of size: no error. The list's walk sees A, B, Z. |

![The two lists](uml/Iterator%20-%20Robust%20-%20Class%20Diagram.png)

**How "fails" works.** `FailFastList` counts its changes: each insertion and each deletion.
Its walk remembers the count it started with and compares the two on every step. A
`dict` does the same with its size: "dictionary changed size during iteration". The org
chart's `Department` uses the same check.

**How "ignores the change" works.** `CopyOnWriteList` holds a tuple, and every change makes
a new tuple. A walk reads the tuple it started with. Nothing is copied when a walk starts;
each change copies instead, so it suits a list that is read often and changed rarely.

**How to change a list during a walk.** Build a new list and put it in place of the old
elements, `items[:] = [item for item in items if item != "B"]`, or walk a copy and change
the original.

| Name | What it does |
|---|---|
| `changed_after_first()` | Walks a collection, calls one change after the first element, and says what the walk did |
| `FailFastList` | A `MutableSequence` whose walk raises `RuntimeError` after an insertion or a deletion |
| `CopyOnWriteList` | A `MutableSequence` whose walk reads a snapshot |
| `change_during_the_walk()` | The `robust` run: each case above |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/iterator/test_robust.py
uv run python -m dev.kaldiroglu.iterator robust
```
