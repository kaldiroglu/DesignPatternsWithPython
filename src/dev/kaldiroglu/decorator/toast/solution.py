"""The same shop with the Decorator: one class for each topping, not one for each combination.

| GoF role          | Class                                                  |
|-------------------|--------------------------------------------------------|
| Component         | `Toastable`, a protocol                                |
| ConcreteComponent | `ToastBread`                                           |
| Decorator         | `Topping`                                              |
| ConcreteDecorator | `Cheese`, `Sausage`, `Tomato`, `Ketchup`, `Salad`, and `Promotion` |

Five topping classes replace the 31 the menu would need, and three things can now be said
that the menu cannot say at all: the same topping twice, a decorator that multiplies
instead of adding, and an order of the decorators that changes the bill.
"""

from dataclasses import dataclass
from typing import ClassVar, Protocol, runtime_checkable


@runtime_checkable
class Toastable(Protocol):
    """The Component: everything a toast can do, with toppings or without.

    A bare slice of bread and a slice under five toppings are the same type here, so a
    decorator can wrap either one, and the code that holds the result cannot tell which.
    """

    def calculate_price(self) -> int: ...

    @property
    def toppings(self) -> tuple[Topping, ...]:
        """The toppings on this toast, the innermost first. Bare bread has none."""
        ...


@dataclass(frozen=True)
class ToastBread:
    """The ConcreteComponent: a slice of toast bread. It knows nothing about toppings, so a
    new topping never means an edit here."""

    name: str = "Toast bread"
    price: int = 5

    def calculate_price(self) -> int:
        return self.price

    @property
    def toppings(self) -> tuple[Topping, ...]:
        return ()

    def __str__(self) -> str:
        return f"{self.name} ({self.price})"


class Topping:
    """The Decorator: a topping is itself something you can order, and it holds the toast it
    was added to.

    Both halves are the pattern. A `Topping` has the `Toastable` members, so a topped toast
    can go anywhere a plain one can. It also holds a `Toastable`, so it passes the question
    down and adds its own answer to what comes back. Being both lets toppings stack without
    limit. Each ConcreteDecorator states only its `name` and its `price`.
    """

    name: ClassVar[str]
    price: ClassVar[int]

    def __init__(self, component: Toastable) -> None:
        self._component = component

    @property
    def component(self) -> Toastable:
        """The toast under this topping: bare bread, or another topping."""
        return self._component

    def calculate_price(self) -> int:
        # Forward, then add. The topping never asks what it sits on.
        return self._component.calculate_price() + self.price

    @property
    def toppings(self) -> tuple[Topping, ...]:
        return (*self._component.toppings, self)

    def __str__(self) -> str:
        return f"Topping [name={self.name}, price={self.price}]"


class Cheese(Topping):
    """A ConcreteDecorator: Cheddar cheese. Repricing it is an edit here and nowhere else."""

    name = "Cheddar cheese"
    price = 3


class Sausage(Topping):
    """A ConcreteDecorator: sucuk sausage."""

    name = "Sucuk sausage"
    price = 3


class Tomato(Topping):
    """A ConcreteDecorator: tomato."""

    name = "Tomato"
    price = 2


class Ketchup(Topping):
    """A ConcreteDecorator: ketchup."""

    name = "Ketchup"
    price = 1


class Salad(Topping):
    """A ConcreteDecorator: Russian salad."""

    name = "Russian salad"
    price = 2


@dataclass(frozen=True)
class Promotion:
    """A decorator that is not a topping.

    Every `Topping` answers `calculate_price()` by adding a number. A decorator is not bound
    to that: it may change the answer it gets back. `Promotion` multiplies, so decoration is
    about behavior, not only about adding up.

    It does not inherit from `Topping`, because it is not something the customer eats and
    must not appear in `toppings`, which a type checker can prove from the type
    `tuple[Topping, ...]`. Having the Component's members is all it needs to join the chain:
    a decorator needs no base class shared with the other decorators, only a type shared
    with what it wraps.

    Its place changes the bill. Outermost it discounts the whole toast; next to the bread it
    discounts only the bread.
    """

    component: Toastable
    description: str
    percentage_off: int

    def calculate_price(self) -> int:
        return self.component.calculate_price() * (100 - self.percentage_off) // 100

    @property
    def toppings(self) -> tuple[Topping, ...]:
        return self.component.toppings  # a discount is not a topping, so it adds nothing

    def __str__(self) -> str:
        return f"Promotion [{self.description}, {self.percentage_off}% off]"


def ayvalik_toast() -> Toastable:
    """Bread under cheese, sausage, tomato, ketchup and Russian salad."""
    return Salad(Ketchup(Tomato(Sausage(Cheese(ToastBread())))))


def step_by_step() -> None:
    """Adds one topping at a time, so the price can be seen climbing."""
    print("Building an Ayvalik toast, one topping at a time:")

    toast: Toastable = ToastBread()
    print(f"  bare bread          {toast.calculate_price()}")
    for label, topping in (("+ cheddar cheese", Cheese), ("+ sucuk sausage", Sausage),
                           ("+ tomato", Tomato), ("+ ketchup", Ketchup),
                           ("+ Russian salad", Salad)):
        toast = topping(toast)
        print(f"  {label:<19} {toast.calculate_price()}")

    # Each step above gave the same name a new toast of the same type: five new
    # responsibilities, and the type never changed.
    for each in toast.toppings:
        print(f"    {each}")


def one_expression() -> None:
    """The finished toast, written the way the chain nests."""
    toast = Salad(
        Ketchup(
            Tomato(
                Sausage(
                    Cheese(
                        ToastBread())))))

    print(f"\nThe whole Ayvalik toast at once: {toast.calculate_price()}")
    for each in toast.toppings:
        print(f"    {each}")


def double_cheese() -> None:
    """Double cheese: one line here, and no class anywhere in the menu."""
    toast = Cheese(Cheese(ToastBread()))

    print(f"\nDouble cheese: {toast.calculate_price()}  (bread 5 + cheese 3 + cheese 3)")
    print("  A decorator wraps a Toastable, and a decorated toast is one too,")
    print("  so nothing stops the same topping being applied again.")


def promotion_position() -> None:
    """A decorator that multiplies, and where it sits changes the bill."""
    discount_outside = Promotion(ayvalik_toast(), "student discount", 25)
    discount_inside = Salad(Ketchup(Tomato(Sausage(
        Cheese(Promotion(ToastBread(), "student discount", 25))))))

    print("\nA 25% discount, same toast, two positions in the chain:")
    print(f"  outermost, so it discounts everything   {discount_outside.calculate_price()}")
    print(f"  innermost, so it discounts only bread   {discount_inside.calculate_price()}")
    print("  Order is a design decision, not a detail. The solution makes it")
    print("  visible and cheap to change; the problem module made it neither.")


def all_four() -> None:
    """The four runs in order, then a check of every number they printed."""
    step_by_step()
    one_expression()
    double_cheese()
    promotion_position()

    full = ayvalik_toast()
    ok = (ToastBread().calculate_price() == 5
          and full.calculate_price() == 16
          and len(full.toppings) == 5
          and Cheese(Cheese(ToastBread())).calculate_price() == 11
          and Promotion(full, "student discount", 25).calculate_price() == 12
          and Salad(Ketchup(Tomato(Sausage(Cheese(
              Promotion(ToastBread(), "student discount", 25)))))).calculate_price() == 14)
    print(f"\nself-check: {'all prices as expected' if ok else 'FAILED'}")
