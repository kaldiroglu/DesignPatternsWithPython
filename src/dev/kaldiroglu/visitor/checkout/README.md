*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Visitor — tax, shipping and receipt lines at a checkout

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main Visitor example. A shop sells books, food and electronics, and every item on the
receipt must be taxed at its own rate: books 5%, food 1%, electronics 20%. That is the
promise of the story. Later the catalog team adds gift cards, which carry no tax and are
not shipped.

## The modules

| Module | What is in it |
|---|---|
| `common.py` | The items of stages two and three (`Item`, `Book`, `Food`, `Electronics`, `GiftCard`), the shop's rates, and `three_items()`, the sample cart. |
| `methods.py` | Stage one: each item class computes its own tax, shipping cost and receipt line. |
| `dispatch.py` | Stage two: `tax_of`, a `functools.singledispatch` function with one registered function per kind of item. |
| `type_tests.py` | Stage three: `tax_of` and `shipping_of`, which test the type of each item with `isinstance`. |
| `solution.py` | The pattern: items that accept an `ItemVisitor`, three visitors, and `Checkout`. |
| `matching.py` | The same check without the pattern: a union of item classes and a `match` statement. |

![The three designs without the pattern](uml/Visitor%20-%20Checkout%20(Problem)%20-%20Class%20Diagram.png)

## The three designs without the pattern

| Stage | Where | What it gets right | What it costs |
|---|---|---|---|
| one | `methods.Item` | Each item computes its own tax. | Every new operation edits every item class. |
| two | `dispatch.tax_of` | The tax rules are in one place, and the three kinds are taxed correctly. | A kind with no registered function goes to the fallback, with no error. |
| three | `type_tests.tax_of`, `shipping_of` | Correct for every kind of item it knows. | A new kind falls into the `else` branch, with no error. |

**Stage two chooses when the program runs.** `tax_of` is a `singledispatch` function.
Python chooses the function from the type the object has when the program runs, so a book
in a list of items still goes to the function for books. The cart of a book for 40, food
for 100 and electronics for 500 has tax 2 + 1 + 100 = 103, and stage two charges 103. The
function that `singledispatch` decorates is the fallback, for every type with no function
of its own. A gift card has none: it goes to the fallback and is taxed at the standard
rate, 20, with no error. The cart then costs 123 in tax.

The module is named `dispatch` because its whole design is that one call: dispatch on the
type of the first argument.

**Where stage three fails.** Stage three charges 103 for the three items, until a gift
card for 100 is added: then it charges tax 123 and shipping 60, where the correct figures
are 103 and 50. The `else` branch charges the standard rates, and nothing tells the
developer that a branch is missing.

**An item class is open.** `common.Item` is an ordinary frozen dataclass. Any module may
add a kind of item by writing a subclass, so nothing lists the kinds of item, and no tool
can tell that a branch or a registration is missing.

## The pattern — `solution.py`

![The pattern](uml/Visitor%20-%20Checkout%20(Solution)%20-%20Class%20Diagram.png)

| Class | GoF role | What it does |
|---|---|---|
| `Item` | Element | Name and price, and an abstract `accept(visitor)` |
| `Book`, `Food`, `Electronics`, `GiftCard` | ConcreteElement | `accept` calls the visitor's method for its own class |
| `ItemVisitor[R]` | Visitor | One abstract method for each kind of item |
| `TaxVisitor`, `ShippingVisitor`, `ReceiptLineVisitor` | ConcreteVisitor | One operation each |
| `Checkout` | ObjectStructure | Walks the cart and sends each item the visitor |

**One method name per element.** Python has no way to give several methods one name and
choose between them by the type of the argument. So the visitor has `visit_book`,
`visit_food`, `visit_electronics` and `visit_gift_card`, as GoF's own sample code has
`VisitElementA` and `VisitElementB` (Design Patterns, p. 337).

**Double dispatch.** `Book.accept(visitor)` calls `visitor.visit_book(self)`. The first
call is chosen by the item's class, and the second by the visitor's class, so the code
that runs depends on both. This is GoF implementation issue 1 (double dispatch).

**A visitor returns what it needs.** `ItemVisitor` is generic in its result, written
`class ItemVisitor[R](ABC)`. `TaxVisitor` is an `ItemVisitor[int]`, and
`ReceiptLineVisitor` is an `ItemVisitor[str]`, over the same items.

**A missing case is an error, not a wrong total.** The visit methods are abstract, so
`ItemVisitor` is an abstract base class, and each visitor inherits from it. When the
catalog team adds `GiftCard`, they add `visit_gift_card`, and a visitor that does not write
it can no longer be created: Python raises `TypeError` and names the method. A type
checker such as mypy reports the same class before the program runs. A protocol would not
do this: a class that does not inherit from it is not checked when it is created.

With visitors the cart with a gift card has tax 103 and shipping 50.

## The same check without the pattern — `matching.py`

The four items are frozen dataclasses with no common base class, and `Item` is a type
alias for their union: `type Item = Book | Food | Electronics | GiftCard`. `tax_of` is one
`match` statement with a case for each class, and its last case is
`case _: assert_never(item)`, not a default. A type checker knows every class of the union,
so it reports a `match` that misses one. This is the same check as the visitor's abstract
methods, without `accept` and the visit methods, and it is what new Python code usually
needs.

The tests show each of these errors: `TypeError` for a class that does not write an
abstract method, and the exact message mypy reports for the others. See
`tests/visitor/Test.md`.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `checkout-problem-stage-one` | `methods.stage_one` | Each item's receipt line, then tax 103 and shipping 50 |
| `checkout-problem-stage-two` | `dispatch.stage_two` | Each item's tax (2, 1, 100: total 103), then the same with a gift card taxed 20 (total 123) |
| `checkout-problem-stage-three` | `type_tests.stage_three` | Tax 103 and shipping 50 for three items |
| `checkout-problem-gift-card` | `type_tests.gift_card` | Tax 123 and shipping 60 once a gift card is added |
| `checkout` | `solution.visitors` | Tax 103 and shipping 50 with a gift card, then the receipt |
| `checkout-match` | `matching.tax_by_match` | Each item's tax with a `match`, and a total of 103 |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/visitor/test_checkout_problem.py tests/visitor/test_checkout_solution.py \
    tests/visitor/test_checkout_errors.py

# the three designs without the pattern, one slide at a time
uv run python -m dev.kaldiroglu.visitor checkout-problem-stage-one
uv run python -m dev.kaldiroglu.visitor checkout-problem-stage-two
uv run python -m dev.kaldiroglu.visitor checkout-problem-stage-three
uv run python -m dev.kaldiroglu.visitor checkout-problem-gift-card

# the pattern, and the same check with a match
uv run python -m dev.kaldiroglu.visitor checkout
uv run python -m dev.kaldiroglu.visitor checkout-match
```
