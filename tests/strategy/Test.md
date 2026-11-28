*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-27*

# Tests — Strategy

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

90 pytest tests in seven test modules, in one flat folder. They check every figure and
every printed line of the Strategy examples: the prices, the thresholds, what each run
prints, and that the runner starts every run.

All 90 are **unit tests**: no network and no files written. Seven check the code itself
(see "Tests that check the code" below). Nineteen start the runner in a separate Python
process, as a trainer does in class.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_pricing_problem.py` | 12 | The three designs without the pattern price Ceyda's basket at 1200.00, 960.00, 720.00 and 800.00. Five string cases in one method. One `case Campaign.` per enum member and no wildcard case. The problem with stage three: `Till` names 3 campaign classes, and Black Friday saves 480.00. What the four stage runs print. |
| `test_pricing_solution.py` | 13 | The same prices from the rules. A rule replaced on a till that exists. One till prices five campaigns. A new campaign is one class that inherits from nothing, and it wins. `Checkout` has no type test, no `match` and no campaign name. Four rule classes, five campaigns, two protocol members. What the three solution runs print. |
| `test_sorting.py` | 8 | The two designs sort the same way and choose at the same sizes (99, 100, 1,000,000). Quicksort handles sorted input of 50,000 elements. The context tests the same two thresholds but contains no `_partition(`. What `sorting-problem` and `sorting-pattern` print. |
| `test_freight.py` | 11 | The pillow is 20 desi; the books are 4.2 kg. The four quotes for each parcel. The flat rate wins one parcel and the band table the other. A fifth carrier is one class. The desk holds only a `RateCard`. What `freight` prints. |
| `test_compositor.py` | 10 | GoF's paragraph at 26 columns: four lines each, worst gap 8 against 5. `ArrayCompositor` makes a first row 33 wide. The naive class takes a `bool`; the context takes a `Compositor` and holds no `bool`. What `gof-layout`, `gof-problem` and `gof-solution` print. |
| `test_homework.py` | 14 | The three homework solutions, as three test classes: `TestSeating` (4), `TestLateFees` (5), `TestValidation` (5). The last test in each checks what its run prints. |
| `test_runner.py` | 22 | With no name, the runner lists all 18 runs. Each of the 18 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. What `gof` and `sorting`, the two runs that only the runner has, print. |
| **Total** | **90** | |

## Tests that check the code

Seven tests check a claim about the code itself, not about its results. A module holds
several classes, so these tests read one class, not the whole file. `printed.code_of`
takes a class and returns its source.

Four read source code:

- `test_every_campaign_is_a_branch` counts `case "` (5) and `def ` (1) in
  `SwitchingCheckout`, and finds the `1000.00` threshold there.
- `test_a_campaign_is_two_edits` counts `case Campaign.` (one per enum member) and
  `case _` (0) in `EnumCheckout`.
- `test_no_branch_in_the_context` checks that the solution's `Checkout` contains no
  `isinstance`, no `match ` and no `STUDENT`, and does contain `self.rule.price_for(`.
- `test_the_branch_moved_rather_than_vanished` reads `problem.Sorter` and `SortingContext`:
  the thresholds in each, `self._quicksort(` and `self._partition(` only in the first, and
  more lines of code in the first than in the context.

Three inspect objects and signatures:

- `test_the_context_only_forwards` reads the signatures of both `Composition` classes
  (`inspect.signature`): the first takes a `bool`, the second takes a `Compositor` and no
  `bool`. Then it checks that a solution `Composition` holds no `bool` (`vars`).
- `test_the_desk_only_forwards` checks that every field of a `ShippingDesk` is a
  `RateCard` (`vars`).
- `test_is_a_class_worth_it` checks that `MinimumLength` and `NoCommonWords` hold one field
  each (`vars`).

The source tests use `printed.code_of`, which removes comments and docstrings. These
classes name in their docstrings what they do not contain, so a search over the raw source
would match the docstring and prove nothing. On 2026-11-28 each of these checks was tried
against a changed copy of the code, and each failed as it should: an `isinstance` call in
`Checkout`; a `match` with a `"STUDENT"` case in `Checkout`; a wildcard case in
`EnumCheckout`; a sixth enum member with no case; a sixth string case; a second method in
`SwitchingCheckout`; a `_partition` method in `SortingContext`; a `bool` field in the
solution `Composition`; a second field in `ShippingDesk`; a second field in `MinimumLength`.

`tests/printed.py` has `tidy_code_of` beside `code_of`. `code_of` rebuilds the source
from its tokens, and that puts a space after every name: `self.rule.price_for(basket)`
comes back as `self .rule .price_for (basket )`. `tidy_code_of` removes the spaces before
`( ) . , : [ ]`, so a test can search for the code as it is written.

## How the tests are written

- **New classes inherit from nothing.** A new campaign (`NewYear`), a new sorter
  (`InsertionSort`) and a new carrier (`Bike`) are small classes defined inside the test.
  The Strategy types are protocols, so each test checks with `isinstance` that the new
  class is accepted as the Strategy.
- **The protocol members.** `typing.get_protocol_members(PricingRule)` is
  `{"name", "price_for"}`.
- **Four classes, five rules.** `test_the_arithmetic` counts the distinct classes in the
  sample campaign book (4) and the rules in it (5), instead of a list of names written in
  the test.
- **No campaign is not `None`.** `Checkout` has no check for `None`; the type hint of its
  `rule` field is `PricingRule`, so a type checker refuses `None`. The test reads that hint,
  and checks that `ShelfPrice` gives a receipt named `NONE` that saves nothing.
- **Stage three has no way to change the campaign.** The test checks that its `Checkout`
  has no `set_` method and no `rule` attribute.
- **Exceptions.** An illegal argument is a `ValueError`. Two tests also check its message.
- **The `match` checks.** The tests count `case "` (5), `case Campaign.` (one per member)
  and the wildcard `case _` (0). A type checker (pyright, with `reportMatchNotExhaustive`
  on) can also report an enum case that is missing.
- **Line counts.** The sorting test compares the non-blank lines of code in the two classes
  after comments and docstrings are removed, so a long docstring cannot change the result.
- **Random lists.** The sorting tests use `random.Random(42)` and compare the two designs
  with each other, so no expected value depends on the numbers.
- **Nested test classes.** `test_homework.py` has three pytest classes, one per homework.
- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list.

## Run it with

```bash
cd "Design Patterns with Python"

# all 90
uv run pytest tests/strategy

# one module
uv run pytest tests/strategy/test_freight.py

# one test
uv run pytest -k test_the_reversal
```
