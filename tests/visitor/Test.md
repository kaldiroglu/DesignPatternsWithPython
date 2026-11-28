*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Tests — Visitor

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

96 pytest tests in nine test modules, in one flat folder. They check every figure and every
printed line of the Visitor examples: the three checkout designs without the pattern and
the gift card each of them taxes wrongly, the checkout with visitors and with a `match`,
the errors that a missing case causes, GoF's compiler before and after the pattern, the
files, the health check, the shop's rule language (Interpreter), the homework, what each
run prints, and that the runner starts every run.

All 96 are **unit tests**: no network. Seventeen start the runner in a separate Python
process, as a trainer does in class, and three more start a second process for a run that
chooses at random. Five run the type checker mypy on a small module written to a temporary
folder. The folder runs in about a second.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_checkout_problem.py` | 12 | The rates. Stage one: each item computes its own tax (103) and shipping (50), and each item class writes all three abstract operations. Stage two: the three kinds are taxed correctly (103), and a gift card has no registered function, so it goes to the fallback at the standard rate (123). Stage three: 103 and 50 for three items, 123 and 60 with a gift card; a new kind of item falls into the `else` branch; three `isinstance` tests, each calling a private function. What the four problem runs print. |
| `test_checkout_solution.py` | 12 | Visitors give tax 103 and shipping 50, with or without a gift card. One visitor returns numbers and another text. `accept` calls the method for the item's own class. `ItemVisitor` has exactly four abstract visit methods, one per item class, and every visitor writes all four. No visitor has a type test. The `match` version: a union of four frozen dataclasses, a case for each and no default, only `assert_never`. `Item` declares a name, a price and `accept`. What the two solution runs print. |
| `test_checkout_errors.py` | 7 | A missing case is an error. Two cases are `TypeError` when the program runs; four are an exact mypy error; one is no error at all. See below. |
| `test_compiler.py` | 11 | The type checker reports `w`, and keeps its state over two runs. The code generator's code. The pretty printer. Before the pattern, the nodes give the same results, each of the four node classes writes the three jobs, and a new job changes `Node` and the four classes. With the pattern a node only accepts. One node, two visitors. What the two gof runs print. |
| `test_file.py` | 10 | `accept` returns the visitor's answer, and a file is read only when allowed. The checks moved into the visitor. A second visitor. `operate` has `isinstance` and `cast`, and the visitor has neither; a third kind of file fails with `AttributeError`. The name became public. Both checks compare with 0.80. What the two random runs print, with fixed random numbers. |
| `test_health_visitor.py` | 8 | More than five years, managers, salaries, the boss. `Boss` is not an `Employee`, and the visitor has one method for five classes. One `isinstance` test. The department managed cannot be read from outside, and every attribute of `Employee` can be set. What the run prints, with fixed choices. |
| `test_rules.py` | 5 | Four products, the limits, the rule as text and the same tree built with `&`, `\|` and `~`, the five frozen rule classes, what the run prints. |
| `test_homework.py` | 13 | The two printers write to the output they are given, and `Account` has only an owner and `accept`. The listing and the total size; the folder walks, and no visitor has a loop. The value -20, the depth 3, the text, four abstract visit methods. What the three homework runs print. |
| `test_runner.py` | 18 | With no name, the runner lists all 16 runs. Each of the 16 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **96** | |

## The errors a missing case causes — `test_checkout_errors.py`

Python reports two of the errors when the program runs. A class that does not write an
abstract method of its base class cannot be created:

- A visitor without `visit_gift_card`: `TypeError: Can't instantiate abstract class OldTax
  without an implementation for abstract method 'visit_gift_card'`.
- A stage-one item class without `tax`: the same `TypeError`, for `'tax'`.

A type checker reports the others before the program runs. Each of these tests writes a
small module to a temporary folder. The module imports the real checkout code and makes one
mistake. The test runs mypy on it, through `mypy.api.run`, with `MYPYPATH` set to `src/`,
and compares the error mypy reports, word for word:

| Mistake | What mypy reports |
|---|---|
| Stage two with no function for `Item`: a `singledispatch` function whose argument may only be a book, food or electronics, called with an `Item` | `Argument 1 to "tax_of" has incompatible type "Item"; expected "Book \| Food \| Electronics"` |
| No `accept`: the loop calls `visitor.visit_book(item)` with an `Item` | `Argument 1 to "visit_book" of "ItemVisitor" has incompatible type "Item"; expected "Book"` |
| A new element, `Voucher`, whose `accept` calls `visitor.visit_voucher(self)` | `"ItemVisitor[R]" has no attribute "visit_voucher"` |
| A `match` over the union of items with no case for `GiftCard` | `Argument 1 to "assert_never" has incompatible type "GiftCard"; expected "Never"` |
| A `visit_gift_card` with a body, not abstract, in the visitor's base class | nothing: the older visitor is created and checked without an error |

The last row is the danger: a default hides the missing case from Python and from mypy.

The mypy tests share one cache folder, made by pytest in a temporary folder, so nothing is
written to the repository. mypy is a development dependency (`uv add --dev mypy`).

## Tests that check the code

These tests check a claim about the code itself, not about its results.

Several read source code. `printed.tidy_code_of` takes a class or a function and returns
its code without comments and docstrings. The four that prove some code contains no X:

- `test_no_type_tests` finds no `isinstance(`, `type(` or `match ` in `TaxVisitor`,
  `ShippingVisitor`, `ReceiptLineVisitor` and `Checkout`.
- `test_the_match` finds the five `case` lines, and nothing after `case _:` but
  `assert_never(item)`.
- `test_type_tests_and_casts` finds no `isinstance(` and no `cast(` in `FileVisitor`.
- `test_the_folder_walks` finds no `for ` and no `children` in `ListingVisitor` and
  `SizeVisitor`.

The others inspect objects: `__abstractmethods__`, `vars()` of a class, `__subclasses__()`,
`__bases__`, `typing.get_type_hints`, `typing.get_args` of the union, `dataclasses.fields`,
and `functools.singledispatch`'s `dispatch` and `registry`.

On 2026-11-28 the four checks were tried against a changed copy of the code, and each
failed as it should, alone in its module; the file was then put back and compared with
`cmp`: an `assert isinstance(gift_card, GiftCard)` in `TaxVisitor.visit_gift_card`; a
`case _:` that returns the standard tax in `matching.tax_of`; an
`assert isinstance(file, XMLFile)` in `FileVisitor.visit_xml_file`; a
`for child in folder.children` in `SizeVisitor.enter_folder`.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list.
- **Random choices.** The file runs use `random.random()` and the factory run uses
  `random.randrange`. Their tests replace that function with one that returns a fixed list
  of numbers. The runner test seeds the random numbers alike in both processes, so the
  two runs print the same lines.

## Run it with

```bash
cd "Design Patterns with Python"

# all 96
uv run pytest tests/visitor

# one module
uv run pytest tests/visitor/test_checkout_errors.py

# one test
uv run pytest -k test_a_match_without_gift_card
```
