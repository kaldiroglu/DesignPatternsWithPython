"""The desks and the customers of a call center.

`CallTaker` is the Handler. It holds the next desk, and its `_pass_on` gives a customer to
that desk; a desk with no next desk tells the customer that no desk can answer. Each desk
writes `answer`: it serves the customers it knows, and passes the others on.

The gold desk serves gold and standard customers, and the VIP desk serves VIP, gold and
standard customers. So each customer is answered by the first desk in the chain that serves
them.
"""

from abc import ABC, abstractmethod


class Customer(ABC):
    """The request: a customer who asks a question and receives an answer."""

    @abstractmethod
    def ask_a_question(self) -> None: ...

    def receive_answer(self, answer: str) -> None:
        print(f"Answer: {answer}")


class StandardCustomer(Customer):
    def ask_a_question(self) -> None:
        print("Standard customer: asking a question.")


class GoldCustomer(Customer):
    def ask_a_question(self) -> None:
        print("Gold customer: asking a GOLD question.")


class VipCustomer(Customer):
    def ask_a_question(self) -> None:
        print("VIP customer: asking a VIP question.")


class CallTaker(ABC):
    """The Handler: a desk, and the next desk in the chain, or `None` at the end."""

    def __init__(self, next_desk: CallTaker | None = None) -> None:
        self._next_desk = next_desk

    @property
    def next_desk(self) -> CallTaker | None:
        return self._next_desk

    @abstractmethod
    def answer(self, customer: Customer) -> None:
        """Serves the customer, or passes the customer on."""

    def _pass_on(self, customer: Customer) -> None:
        """Gives the customer to the next desk. A desk with no next desk tells the customer
        so.
        """
        if self._next_desk is None:
            customer.receive_answer("No desk can answer you.")
        else:
            self._next_desk.answer(customer)


class StandardCallTaker(CallTaker):
    """A ConcreteHandler: serves standard customers only."""

    def answer(self, customer: Customer) -> None:
        print("StandardCallTaker received a customer.")
        if isinstance(customer, StandardCustomer):
            customer.ask_a_question()
            customer.receive_answer("Here is your answer!")
        else:
            self._pass_on(customer)


class GoldCallTaker(CallTaker):
    """A ConcreteHandler: serves gold customers, and standard customers too."""

    def answer(self, customer: Customer) -> None:
        print("GoldCallTaker received a customer.")
        if isinstance(customer, GoldCustomer | StandardCustomer):
            customer.ask_a_question()
            customer.receive_answer("Here is your GOLD answer!")
        else:
            self._pass_on(customer)


class VipCallTaker(CallTaker):
    """A ConcreteHandler: serves VIP customers, and gold and standard customers too."""

    def answer(self, customer: Customer) -> None:
        print("VipCallTaker received a customer.")
        if isinstance(customer, VipCustomer | GoldCustomer | StandardCustomer):
            customer.ask_a_question()
            customer.receive_answer("Here is your VIP answer!")
        else:
            self._pass_on(customer)


def standard_first() -> CallTaker:
    """The chain of the call center: standard, then gold, then VIP."""
    return StandardCallTaker(GoldCallTaker(VipCallTaker()))


def three_customers() -> list[Customer]:
    """One customer of each kind, in the order the runs send them."""
    return [StandardCustomer(), GoldCustomer(), VipCustomer()]


def _call(first: CallTaker) -> None:
    """Sends the three customers to the first desk, with a blank line after each."""
    for customer in three_customers():
        first.answer(customer)
        print()


def call_center() -> None:
    """Each customer is answered by the first desk that serves them: standard, gold, VIP."""
    _call(standard_first())


def vip_first() -> None:
    """The VIP desk first: it serves every customer, so it answers all three calls."""
    _call(VipCallTaker(GoldCallTaker(StandardCallTaker())))
