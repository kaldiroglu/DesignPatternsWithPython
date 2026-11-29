"""An Ayvalik toast, sold by the ingredient: bread 5, cheddar cheese 3, sucuk sausage 3,
tomato 2, ketchup 1, Russian salad 2. A customer picks any combination, and may add a
topping after ordering, while the toast is still on the grill.

`problem` is the shop without the pattern: one class for each item on the menu, and so one
class for each combination of toppings. `solution` is the Decorator: one class for each
topping, wrapped around a slice of bread, and a promotion that multiplies instead of adding.
"""
