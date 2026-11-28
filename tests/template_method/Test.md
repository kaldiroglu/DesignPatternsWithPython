*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Tests — Template Method

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

63 pytest tests in six test modules, in one flat folder. They check every figure and every
printed line of the Template Method examples: the files each format makes, the audit log
after each design, which methods are template methods, primitive operations and hooks, the
order of a repeated task's steps and its waits, what each run prints, and that the runner
starts every run.

All 63 are **unit tests**: no network and no files written. Seventeen check the code
itself (see "Tests that check the code" below). Twelve start the runner in a separate
Python process, as a trainer does in class. One measures real time: ten repetitions a tenth
of a second apart, which takes about one second.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_export_problem.py` | 12 | Stage one makes the right CSV and HTML files and audits both, and each copy writes the permission check and the audit line once. Stage two makes both files and audits both, with three `match` statements and one case per format in each. Stage three: the Markdown file is right and Mert is refused, but after a CSV and a Markdown export the audit log has one line; `MarkdownExport` never calls `_record_audit`, and `CsvExport` calls it once. A refused export raises `ExportNotAllowedError` in every design and audits nothing. What the three problem runs print. |
| `test_export_solution.py` | 12 | Three exports give three audit lines. What the two solution runs print. A user who may not export is refused by every format. `export` is marked `@final` and no format defines one; Python itself still lets a subclass override it. `_header`, `_row` and `_extension` are the abstract steps, `_footer` is a hook that adds nothing; a format without `_extension` cannot be created. Each format defines only its text methods, and none names `may_export` or `audit.record`. |
| `test_application.py` | 8 | What the two gof runs print. Both versions give the same steps. A file the application cannot open adds nothing. `open_document` is marked `@final`; `_can_open_document` and `_do_create_document` are abstract, the hook is not, and `do_read` is `Document`'s abstract step. Only the spreadsheet overrides the hook. A factory method that returns `None` stops the algorithm. |
| `test_task.py` | 8 | The client's print task prints ten times and waits nine times, one second each. Ten repetitions a tenth of a second apart take at least 0.9 seconds and less than 1.0. The `task` run prints the client's lines. The order of the steps. A stop ends the repetitions, still cleans up, and stays set. A task that raises skips `_clean`. `run` is marked `@final`, `_do_task` is the only abstract step, the four hooks have a body. Which hooks each task overrides. |
| `test_homework.py` | 10 | Three test classes. `TestThreeCallCenters` (5): Istanbul stores everything; Ankara's short recording is rejected; Izmir stores nothing; a call center cannot replace the private verification; the `hw-callcenter` run. `TestFirstDay` (2): the equipment hook gives an employee a laptop and a contractor nothing; the `hw-onboarding` run. `TestRecordFile` (3): blank lines are skipped; the file is closed when a line fails; the `hw-recordfile` run. |
| `test_runner.py` | 13 | With no name, the runner lists all 11 runs. Each of the 11 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **63** | |

## Tests that check the code

Seventeen tests check a claim about the code itself, not about its results.

Seven read source code. `printed.tidy_code_of` takes a class and returns its code without
comments and docstrings:

- `test_stage_one_copies_the_shared_steps` (two classes) counts `user.may_export` and
  `_audit.record(` once in each copy.
- `test_stage_two_has_three_matches` counts `match file_format:` three times and
  `case Format.` three times per member of `Format`.
- `test_markdown_export_never_calls_record_audit` counts `_record_audit(` in
  `MarkdownExport` (none) and in `CsvExport` (one). `MarkdownExport`'s docstring names
  `_record_audit`, so the test passes only because docstrings are stripped.
- `test_subclasses_never_mention_permission_or_audit` (three classes) counts
  `may_export` and `audit.record` in each format: none.

Ten inspect objects:

- `test_the_template_method_is_final`, `test_the_kinds_of_method` (task and gof) and
  `test_verification_cannot_be_skipped` read the `__final__` marker that `typing.final`
  sets on the template method.
- The same tests and `test_abstract_steps_and_one_hook` read `__abstractmethods__` and
  `vars()` of the abstract class.
- `test_subclasses_write_only_the_text`, `test_which_hooks_each_task_overrides` and
  `test_only_the_spreadsheet_uses_the_hook` read the methods each subclass defines itself
  (`vars()`).
- `test_final_is_checked_by_type_checkers_only` and
  `test_a_format_without_a_step_cannot_be_created` create a subclass and check what Python
  does at run time: an override of `export` is allowed, a missing abstract step raises
  `TypeError`.

On 2026-11-28 the checks that say something is absent were tried against a changed copy of
the code, and each failed as it should: a `_record_audit` call in `MarkdownExport`; a
`may_export` read in `CsvExporter`; an `_audit.record` call in `HtmlExporter`; an
`export` method in `MarkdownExporter` (two tests failed); an `_about_to_open_document`
method in `DrawApplication`.

## How the tests are written

- **`@final` is tested for what it is.** The marker is read, and a second test shows that
  Python does not enforce it, so no test claims more than the language gives.
- **Waits are counted, not waited for.** `CountingStop` is a `threading.Event` that records
  each wait and returns at once, so the client's nine one-second waits are checked in no
  time. One other test waits for real, with a short interval.
- **Exceptions.** A refused export raises `ExportNotAllowedError`, a `PermissionError`; a
  bad record raises `ValueError`; the test checks the message too.
- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list. An empty string in the list is an empty line, as the task
  prints them.
- **Nested test classes.** `test_homework.py` groups its tests in three pytest classes.

## Run it with

```bash
cd "Design Patterns with Python"

# all 63
uv run pytest tests/template_method

# one module
uv run pytest tests/template_method/test_export_solution.py

# one test
uv run pytest -k test_the_markdown_export_is_missing_from_the_audit
```
