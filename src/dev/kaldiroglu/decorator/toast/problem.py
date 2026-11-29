"""The toast shop without the pattern: one class for each item on the menu.

A toast is defined by the toppings on it, so "one class per toast" turns into "one class per
combination of toppings". The prices are all right, which is why the design passes review.
The cost is elsewhere:

- `CheeseToast` returns 8: bread and cheese in one number. Neither part exists on its own
  anywhere in this module, so neither can be repriced on its own.
- The price of tomato is not stored, it is scattered: there is no tomato class, and the
  `+ 2` is written in two unrelated subclasses.
- `CheeseSausageToast` cannot take its prices from `CheeseToast` and `SausageToast`. Each
  parent's price already includes the bread, so the class copies both numbers by hand and
  takes the bread off once, a subtraction nobody can check, because no class here says what
  the bread costs.
- With the five toppings the decorated shop offers, a class per combination is
  2 ** 5 - 1 = 31 classes. This module has five.
"""

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

TOPPING_COUNT = 5
"""Cheese, sausage, tomato, ketchup and salad: the five toppings the decorated shop offers."""


@runtime_checkable
class Toast(Protocol):
    """What every toast on the menu can do: say its name and its price."""

    @property
    def name(self) -> str: ...

    def calculate_price(self) -> int: ...


class AbstractToast(ABC):
    """The root of the menu: every toast the shop sells is a subclass of this class."""

    name: str

    @abstractmethod
    def calculate_price(self) -> int: ...

    def __str__(self) -> str:
        return f"{self.name} = {self.calculate_price()}"


class CheeseToast(AbstractToast):
    name = "Cheese toast"

    def calculate_price(self) -> int:
        # 8 is bread plus cheese, in one number.
        return 8


class CheeseTomatoToast(CheeseToast):
    """Cheese toast, with tomato.

    The base class makes a claim: a cheese-and-tomato toast is a cheese toast. Inheritance
    is used here to reuse a `+ 2`, not to state a real subtype, and it fixes the order:
    "tomato added to a cheese toast" is now a class, not a choice made at the counter.
    """

    name = "Cheese tomato toast"

    def calculate_price(self) -> int:
        return super().calculate_price() + 2


class SausageToast(AbstractToast):
    name = "Sausage toast"

    def calculate_price(self) -> int:
        return 8


class SausageTomatoToast(SausageToast):
    """Sausage toast, with tomato: the `+ 2` for tomato, written for the second time."""

    name = "Sausage tomato toast"

    def calculate_price(self) -> int:
        return super().calculate_price() + 2


class CheeseSausageToast(AbstractToast):
    """Cheese and sausage: the class whose prices are copied by hand.

    Taking both parents does not help. `CheeseToast` and `SausageToast` each return a price
    that already holds the bread, and a class with both of them as base classes gets the
    first one's `calculate_price`: 8, not 11. So the class takes the plain base class and
    copies the numbers out of both.
    """

    name = "Cheese sausage toast"

    def calculate_price(self) -> int:
        # Copied out of CheeseToast (8) and SausageToast (8), less the bread that would
        # otherwise be charged twice. The 5 is a guess: no class here says what bread costs.
        return 8 + 8 - 5


def menu() -> list[Toast]:
    """The five items the shop can sell, one class each."""
    return [CheeseToast(), CheeseTomatoToast(), SausageToast(), SausageTomatoToast(),
            CheeseSausageToast()]


def combinations(toppings: int) -> int:
    """A class for each combination of `toppings` toppings: each topping is on or off, and
    no topping at all is the bare bread."""
    return (1 << toppings) - 1  # 2 to the power of toppings, less one


def show_menu() -> None:
    """The menu the shop can sell, one class per item."""
    print("The menu, one class per item:")
    for toast in menu():
        print(f"  {toast}")


def cannot_sell() -> None:
    """What the menu cannot sell, because a toast's toppings are fixed by its class."""
    print("""What the shop cannot sell:
  cheese + ketchup            no class
  sausage + tomato + salad    no class
  tomato added to a sausage toast, at the counter, after ordering
                              no class, and no way to write one

Adding a topping is a code change. Adding it to an order already
placed means making a new toast: a toast's toppings are fixed by its
class, and its class was chosen when the toast was made.""")


def count_combinations() -> None:
    """The counting argument: how many classes a class per combination needs."""
    items = menu()
    print(f"""With {TOPPING_COUNT} toppings, a class per combination is 2^{TOPPING_COUNT} - 1 = \
{combinations(TOPPING_COUNT)} classes.
This module has {len(items)}, and one of those five items already needed
hand-copied prices, because each parent's price includes the bread.
""")
    prices = [toast.calculate_price() for toast in items]
    ok = prices == [8, 10, 8, 10, 11] and combinations(TOPPING_COUNT) == 31
    print("self-check: prices as expected" if ok else "self-check: FAILED")
