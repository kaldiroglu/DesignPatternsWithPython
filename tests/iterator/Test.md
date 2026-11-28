*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Tests — Iterator

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

94 pytest tests in seven test modules, in one flat folder. They check every figure and
every printed line of the Iterator examples: the orders of the walks, the differences
between two charts, what each walk does when its collection changes, what each run prints,
and that the runner starts every run.

All 94 are **unit tests**: no network and no files written. Ten check the code itself
(see "Tests that check the code" below). Seventeen start the runner in a separate Python
process, as a trainer does in class.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_orgchart_problem.py` | 11 | Stage one: payroll pays everyone once, and a caller that removes Ali from the real list removes him from the department. Stage two: a tuple in one order, which cannot be changed, and a new one on every call. Stage three: two orders by callback; the change report finds the new head of sales and all three changes only after copying both charts, answers `None` for equal charts and sees a size change. What the four problem runs print. |
| `test_orgchart_solution.py` | 20 | What the two solution runs print. The two orders differ only in rows 4 and 5. `zip(company, reorganized)` finds the three changes. The report stops at the first of three changes, reads two people of each chart and no more, finds all three to the end, and sees a size change either way. Two walks keep their own positions. The department has no public member that gives out a list. A walk sees a person added where it has not been yet, and raises `RuntimeError` when the members it is reading change. Both walks end with `StopIteration`. `in`, `list`, `min` and `next` work on a department. The walks and the report copy nothing. The two iterator classes give the same orders as the generators, follow the iterator protocol, keep their own positions, and the run that compares them. |
| `test_lists.py` | 14 | One cursor gives 3 pairs; two iterators give 9. What the four gof runs print. One client walks a list and a chain list; a reverse iterator walks the same list backwards. `current_item()` past the end raises `IndexError`. `PrintNEmployees` stops after two; a traverser that never stops answers `True`. Lists hold 9 items and refuse a 10th index. The `Iterator` protocol has four members and the three iterators match it. The list of the problem has the four walk operations; the two lists of the solution have none. |
| `test_file_system.py` | 11 | What the `filesystem` run prints, blank lines included. Moving a file and a directory; copying a file and a directory; deleting a directory with no parent. A folder is one element of its directory. A directory has no public member that gives out its list, and `DirectoryIterator` is in the same module as `Directory`. `iter(directory)` is a `DirectoryIterator`. Every element matches the `Storage` protocol. `rename`, `save` and `print_list`. |
| `test_robust.py` | 9 | `FailFastList` and `dict` fail after A; `CopyOnWriteList` and a copy ignore the change; a `list` never fails and sees D; replacing an element does not fail; building a new list removes B safely; removing and popping fail a `FailFastList` walk. What the `robust` run prints. |
| `test_homework.py` | 11 | Three test classes. `TestPartsOfABicycle` (5): 72 spokes in one line; parts only, without the wheel, the hub or a service; the walk ends with `StopIteration`; a line needs a quantity of at least 1 and an unknown line cannot change; the `hw-bom` run. `TestBusinessDays` (3): five business days in the week; the object holds two dates and the holidays and nothing else; the `hw-calendar` run. `TestPaging` (3): stopping at p1a fetches 2 pages; walking to the end fetches 4, and no more after the end; the `hw-paging` run. |
| `test_runner.py` | 18 | With no name, the runner lists all 16 runs. Each of the 16 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **94** | |

## Tests that check the code

Ten tests check a claim about the code itself, not about its results.

One reads source code. `printed.tidy_code_of` and `printed.code_of` take a class or a
function and return its code without comments and docstrings:

- `test_the_walks_copy_nothing` checks that `Department`, `first_difference` and
  `all_differences` contain no `list(`, `tuple(`, `copy` or `sorted(`, and that each of
  the two report functions calls `zip` once.

Nine inspect objects:

- `test_the_department_gives_out_no_lists` and `test_the_list_is_hidden` read the public
  members of a `Department` and a `Directory` (`dir`, without names that start with `_`) and
  check that none of them is a `list` or a `tuple`.
- `test_the_iterator_sits_beside_the_directory` compares the `__module__` of
  `DirectoryIterator` and `Directory`.
- `test_the_iterator_has_gofs_four_operations` reads the protocol's members
  (`typing.get_protocol_members`).
- `test_the_cursor_is_in_the_list` reads the members of `CursorList`, `List` and
  `ChainList` (`dir`).
- `test_no_list_of_dates_is_stored` reads the fields of `BusinessDays`
  (`dataclasses.fields`): `start`, `end` and `holidays`.
- `test_the_iterator_classes_follow_the_protocol`, `test_the_directory_iterator_follows_the_protocol`
  and `test_every_element_is_storage` check objects with `isinstance` against
  `collections.abc.Iterator` and the `Storage` protocol.

On 2026-11-28 the checks that say something is absent were tried against a changed copy of
the code, and each failed as it should: a `list(` call in `Department.by_level`; a
`tuple(` around one chart in `all_differences`; a method named `copy_of` on `Department`; a
`members` property on `Department`; an `elements` property and a `contents` property on
`Directory`; a `first` method on `List`; a fifth member, `reset`, in the `Iterator`
protocol; a stored tuple of days in `BusinessDays`.

## How the tests are written

- **Generators and classes side by side.** The org chart's walks are generators; the same
  walks as classes are tested against them, so each is checked against the other as well
  as against the lines written in the tests.
- **`zip` is the side-by-side walk.** `test_two_charts_walked_side_by_side_with_zip` reads
  as the code a Python developer writes: a comprehension over `zip(company, reorganized)`.
- **Counting what is read.** `test_the_first_difference_reads_no_further` passes two
  generators that write each person they give out into a list, so the test sees how far
  the report read.
- **Exceptions.** A change during a walk raises `RuntimeError`; the test also checks the
  message. A walk past the end raises `StopIteration` for the protocol, and `IndexError`
  for GoF's `current_item()`. A bad quantity or an unknown line raises `ValueError`.
- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list. An empty string in the list is an empty line, as the file
  system run prints them.
- **Nested test classes.** `test_homework.py` groups its tests in three pytest classes.

## Run it with

```bash
cd "Design Patterns with Python"

# all 94
uv run pytest tests/iterator

# one module
uv run pytest tests/iterator/test_orgchart_solution.py

# one test
uv run pytest -k test_two_charts_walked_side_by_side_with_zip
```
