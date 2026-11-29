*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Decorator — an Ayvalik toast, sold by the ingredient

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The second example. A toast shop sells bread at 5, Cheddar cheese at 3, sucuk sausage at
3, tomato at 2, ketchup at 1 and Russian salad at 2. A customer picks any toppings, and
may add one after ordering, while the toast is on the grill.

## The modules

| Module | What it shows |
|---|---|
| `problem` | One class for each item on the menu |
| `solution` | One class for each topping, wrapped around bread, and a promotion |

## Without the pattern

![Without the pattern](uml/Decorator%20-%20Toast%20(Problem)%20-%20Class%20Diagram.png)

The five menu items cost 8, 10, 8, 10 and 11, and all are right. But the price of tomato
is written in two classes. `CheeseSausageToast` copies both prices by hand and takes the
bread off once, as `8 + 8 - 5`: each parent's price already includes the bread, so a class
with both parents as bases still takes one price, 8. Five toppings make 31 combinations,
and the module has 5 of them. A toast's toppings are fixed by its class, so nothing can be
added to a toast already made.

## The Decorator

![The Decorator](uml/Decorator%20-%20Toast%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Toastable` | Component | A protocol: `calculate_price()` and `toppings` |
| `ToastBread` | ConcreteComponent | A slice of bread, 5 by default |
| `Topping` | Decorator | Holds the toast under it, and adds its own price |
| `Cheese`, `Sausage`, `Tomato`, `Ketchup`, `Salad` | ConcreteDecorator | A name and a price each |
| `Promotion` | ConcreteDecorator | Takes a percentage off what it wraps |

- The Ayvalik toast, all five toppings, costs 16. `toppings` gives them innermost first,
  as a tuple, so a caller cannot change the toast.
- The same topping twice is one line: double cheese costs 11.
- `Promotion` multiplies, and its place changes the bill: outermost it takes 25% off 16
  and gives 12; next to the bread it takes 25% off 5 and gives 14. It is not a `Topping`,
  so a type checker refuses it among the toppings.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `toast-problem-menu` | `problem.show_menu` | The five menu items and their prices |
| `toast-problem-cannot-sell` | `problem.cannot_sell` | What the menu cannot sell |
| `toast-problem-combinations` | `problem.count_combinations` | 31 classes for five toppings |
| `toast-step-by-step` | `solution.step_by_step` | The price climbing from 5 to 16 |
| `toast-one-expression` | `solution.one_expression` | The whole toast in one expression |
| `toast-double-cheese` | `solution.double_cheese` | Double cheese: 11 |
| `toast-promotion-position` | `solution.promotion_position` | 12 outermost, 14 innermost |
| `toast-all-four` | `solution.all_four` | The four solution runs and a check |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/decorator/test_toast_problem.py tests/decorator/test_toast_solution.py
uv run python -m dev.kaldiroglu.decorator toast-problem-menu
uv run python -m dev.kaldiroglu.decorator toast-promotion-position
```
