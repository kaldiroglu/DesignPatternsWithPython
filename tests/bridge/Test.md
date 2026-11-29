*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Tests — Bridge

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

154 pytest tests in nine test modules, in one flat folder. They check every figure and every
printed line of the Bridge examples: the three notification designs without the pattern,
the notification Bridge and its two variations, departments and document stores, shapes on
two devices, the basic example, the override that breaks its promise, GoF's window, the
retrofit, the homework, what each run prints, and that the runner starts every run.

All 154 are **unit tests**: no network and no files written. One variation takes a lock,
but no test starts a thread. Twenty-seven start the runner in a separate Python process,
as a trainer does in class. The folder runs in about a second.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_notifications_problem.py` | 14 | Stage one works over every channel, and a long digest over SMS raises `ValueError`; its code has 9 channel branches, 3 of them SMS, and the SMS limit in 2. Stage two works, both urgent classes retry, and the class count is the product of the axes, counted from the Bridge module. Stage three sends Bora an email though he prefers SMS, inherits from `EmailSender` and holds no channel. All three designs put the same messages on the wire. What the four stage runs print. |
| `test_notifications_solution.py` | 28 | Every kind over every channel; the retry written once; each channel's limit asked for and kept, the digest's too; the subject folded into the body on SMS; the channel changed on a live notification; a digest that holds messages, and keeps them after a failed flush; a fax channel written in the test that inherits nothing; a new kind written in the test; 3 + 3 classes counted from the module; a notification needs a channel; the module calls no `isinstance`. The factory follows each preference, keeps kind and channel apart, and re-routes a kind. The pooled channel serves three notifications over one connection, against three connections without it, and changes nothing a caller sees. The three designs send the same urgent email. What the seven runs print. |
| `test_file.py` | 21 | Stage one keeps 5 and 2 versions on Evernote and all 8 for insurance on FileNet; its code has 6 store branches and the rule in 5. Stage two works, and the Evernote calls are in both classes. Stage three has the store as a base class and no attribute to change. The Bridge keeps versions `[4, 5, 6, 7, 8]` for finance on every store, does not list deleted versions, moves a live manager to another store, has a provider with no manager operations, and is 2 + 3 classes counted from the module; no class is called an adapter. Vendor ids are not reused. What the five runs print. |
| `test_shapes.py` | 15 | A circle is 1 call on MacOS and 16 lines on XWindows; it moves between devices; each shape builds from the primitives; the drawer has three primitives and none names a shape; the problem design binds the device to the class, with 4 abstract and 6 leaf classes counted from the module. The basic example: 2 + 2 classes, against 4 leaves and 2 refinements; the refinement holds its implementation. What the two shape runs and the two basic runs print. |
| `test_violation.py` | 6 | The parent prints, the subtype prints nothing, a caller holding two objects sees one line, `a_string_variable` is `None` until `do_it` runs, and the fix holds the implementation in an attribute. What the run prints. |
| `test_window.py` | 16 | Without the pattern: each platform draws its own way, a window kind is one class per platform, the platform is fixed, the X code is in three classes, and the counts. With it: one kind on both platforms, both kinds on one platform, `imp` changed on a live window, 7 PM calls against 3 X calls, a web platform written in the test, and a window needs an implementation. Both designs draw the same icon window, and 9 classes become 6, counted from the modules. What the two runs print. |
| `test_retrofit.py` | 6 | The engine's own callers still work and its sessions are closed; the quarterly report works over it; a second engine changes no report; the engine changes on a live report; `VendorClient` has no `submit`; two report kinds and two engines, counted from the module. |
| `test_homework.py` | 19 | Statement run: one invoice on three media, a spoken rendering with no markup or line breaks, `Medium` with five members, six classes, and a document that holds only the protocol. Payment desk: 333.34, 333.33 and 333.33 on every provider, cash settled at once, no member that returns a `bool`, refunds, six classes, and a plan of one raises `ValueError`. Route planner: different seconds on the two maps, each kind's preference, the vendor's step-free route through Sisli, no route kind's code names a provider, and an unknown leg raises `ValueError`. What the three runs print. |
| `test_runner.py` | 29 | With no name, the runner lists all 26 runs. Each of the 26 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. There are 26 runs and none for the retrofit. |
| **Total** | **154** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results. Each reads code
with `printed.code_of` or `printed.tidy_code_of`, which leave out comments and docstrings.

- `test_branches_multiply` counts the `case` lines of `SwitchingNotifier` and the uses of
  `Transports.SMS_LIMIT` and `Transports.PUSH_LIMIT` in it.
- `test_the_rules_leak` counts the store branches of `SwitchingFileManager` and the five
  `[:-` slices that apply the retention rule.
- `test_the_bridge_module_never_tests_a_type` proves that `notifications/classic.py` has no
  `isinstance(` call. The run of that module prints the word, so the test looks for the
  call, with `tidy_code_of`.
- `test_no_provider_reaches_the_abstraction` proves that the code of `RoutePlanner` and its
  three route kinds names neither `InHouseMaps` nor `VendorMaps`.

On 2026-11-29 each test was tried against a changed copy of its module, and each failed as
it should, alone in the folder: `SwitchingNotifier._send_digest` was given the line
`_ = Transports.SMS_LIMIT` in its SMS branch; `SwitchingFileManager.save` the line
`_ = [][:-2]` in the FileNet insurance branch; `Notification._dispatch` the lines
`if isinstance(self.channel, SmsChannel): pass`; and `FastestRoute._score` the lines
`if isinstance(self.maps, InHouseMaps): pass`. Each file was then put back and compared
with `cmp`.

The first version of the `isinstance` test used `code_of`, which writes `isinstance (`
with a space, so it could not fail. The changed copy showed that, and the test now uses
`tidy_code_of`.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each run test
  compares the whole list.
- **Counted from the classes.** A class count, such as 3 + 3 or 9 against 6, is counted from
  the classes a module defines, with `inspect.isabstract`, `__subclasses__()` and
  `typing.get_protocol_members`. The runs of `basic`, `shape`, `gof` and `statement_run`
  count with `__subclasses__()`, so no test subclasses those classes. The one test
  subclass, a new notification kind, subclasses `Notification`, which no run counts.
- **Protocols, not names.** Whether an object is a channel, a provider or a medium is
  checked with `isinstance` against protocols marked `@runtime_checkable`. The fax channel,
  the web window platform and the new notification kind are written inside the tests.

## Run it with

```bash
cd "Design Patterns with Python"

# all 154
uv run pytest tests/bridge

# one example
uv run pytest tests/bridge/test_notifications_solution.py

# the runner
uv run pytest tests/bridge/test_runner.py
```
