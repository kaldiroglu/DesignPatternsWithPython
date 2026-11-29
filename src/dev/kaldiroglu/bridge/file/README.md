*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Bridge — departments and document stores

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Two departments keep documents under different retention rules: finance keeps the last
five versions, insurance the last two. Three vendors store the documents: Evernote,
SharePoint and FileNet. Each vendor has its own calls and its own way of naming a version.

The departments change when the rules change; the stores change when a contract changes.
The same three designs without the pattern are tried here as in `notifications`, and the
same thing goes wrong in each.

## The modules

| Module | What it shows |
|---|---|
| `stores` | The two axes as enums, the three vendor services, and the document the runs save |
| `switching` | Stage one: one class with a `match` on the department and on the store |
| `class_per_pair` | Stage two: a class for every pair of department and store |
| `inherited_store` | Stage three: the store is the base class of the manager |
| `solution` | The Bridge: a file manager holds a `FileProvider` |

## Stage one: a `match` on each axis

![Stage one](uml/Bridge%20-%20Files%20(Problem%20Switch)%20-%20Class%20Diagram.png)

`SwitchingFileManager.save` has six branches, and the retention rule is written in five of
them. The branch for insurance on FileNet never deletes a version. After eight drafts the
run prints `kept 8, allowed 2`. Nothing raises an error; only an auditor would find it.

## Stage two: a class for every pair

![Stage two](uml/Bridge%20-%20Files%20(Problem%20Class%20Per%20Pair)%20-%20Class%20Diagram.png)

Both rules are right, and each is written by hand. `FinanceEvernoteManager` and
`InsuranceEvernoteManager` differ by one number, and their Evernote calls are the same. Two
departments and three stores are six such classes, and a fourth store is two more.

## Stage three: the store as a base class

![Stage three](uml/Bridge%20-%20Files%20(Problem%20Inherited%20Store)%20-%20Class%20Diagram.png)

The rule is written once now. But the store is the base class, so it was fixed when the
class was written. No line of code can move `EvernoteBoundFinanceManager` to SharePoint.

## The Bridge

![The Bridge](uml/Bridge%20-%20Files%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `FileManager` | Abstraction | Holds a `FileProvider` in `provider`; `save` applies the rule once |
| `FinanceFileManager`, `InsuranceFileManager` | RefinedAbstraction | Each sets `retained_versions` |
| `FileProvider` | Implementor | A protocol of storage primitives: `open`, `read`, `write`, `versions`, `delete_version` |
| `EvernoteProvider`, `SharepointProvider`, `FileNetProvider` | ConcreteImplementor | Each vendor's store |

`InMemoryProvider` is a plain base class the three stores share, so that each run keeps its
documents in memory. It is not part of the pattern.

Two departments and three stores are five classes and six combinations. The provider does
not repeat the manager's operations: it has no `save`, and a test checks its members. The
same manager object moves to another store while the program runs: `finance.provider =
FileNetProvider()`.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `files-problem-stage-one` | `switching.stage_one` | Eight drafts, and FileNet keeps all eight |
| `files-problem-stage-two` | `class_per_pair.stage_two` | Both rules right, and the count of classes |
| `files-problem-stage-three` | `inherited_store.stage_three` | The rule written once, and the store fixed |
| `files-combinations` | `solution.combinations` | Every department on every store, from five classes |
| `files-swap` | `solution.swap` | The same manager moved to FileNet |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/bridge/test_file.py
uv run python -m dev.kaldiroglu.bridge files-problem-stage-one
uv run python -m dev.kaldiroglu.bridge files-combinations
uv run python -m dev.kaldiroglu.bridge files-swap
```
