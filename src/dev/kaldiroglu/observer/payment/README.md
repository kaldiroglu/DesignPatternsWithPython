*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Observer — an invoice with an Observable base class

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

An invoice tells the boss and the accountant when a payment is made. Everything is in
`invoice.py`.

![An invoice and two observers](uml/Observer%20-%20Payment%20-%20Class%20Diagram.png)

| Class | GoF role | What it does |
|---|---|---|
| `Observable` | Subject | A base class with a list of observers and a "changed" flag: `add_observer`, `delete_observer`, `set_changed`, `notify_observers`. |
| `Observer` | Observer | A protocol: `update(observable, arg)`. |
| `Invoice` | ConcreteSubject | Inherits from `Observable`. `pay_balance` lowers the balance, sets the flag and notifies. |
| `Boss`, `Accountant` | ConcreteObserver | Each prints the invoice in its own way. |

This example shows a subject that is a base class the observed class must inherit:

- **The invoice gets its observers by inheritance.** The subject's code is in
  `Observable`, and `Invoice` has none of it.
- **Every change needs two calls.** `notify_observers` does nothing unless `set_changed`
  was called first, and then it clears the flag. A class that forgets `set_changed` tells
  nobody, and nothing reports the mistake.
- **The order is a rule of the base class.** `Observable` tells the last observer added
  first. The boss is added first, but the accountant is told first.

Each invoice gets a number, 1, 2, 3, in the order the invoices are made, so the number in
the printed lines depends on how many invoices were made before. The balance is a
`Decimal` held to two places, so it prints as `5000.00`.

## One run

| Run name | Function | What it prints |
|---|---|---|
| `payment` | `invoice.two_payments` | Both observers hear about the first payment, the accountant first; after the boss is removed, only the accountant hears about the second. |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/observer/test_invoice.py
uv run python -m dev.kaldiroglu.observer payment
```
