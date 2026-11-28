"""Stage three: one checkout subclass per campaign, and the till that must name them all."""

from abc import ABC, abstractmethod
from typing import ClassVar

from dev.kaldiroglu.strategy.pricing.domain import Basket, Money, Receipt, sample_basket


class Checkout(ABC):
    """Stage three: one class per campaign, joined by inheritance.

    This is the best of the three designs. Each rule is its own class, so each can be read
    and tested on its own, and a new campaign is a new class, not an edit to a method that
    already works for five others. This is where a careful team arrives.

    But it also decides that a till is its campaign. The rule is the object's class, and an
    object cannot change its class.
    """

    campaign_name: ClassVar[str]
    """What to print above the total."""

    @abstractmethod
    def _price_for(self, basket: Basket) -> Money:
        """What this campaign charges for the basket."""

    def ring(self, basket: Basket) -> Receipt:
        return Receipt(self.campaign_name, basket.list_total, self._price_for(basket))


class PlainCheckout(Checkout):
    """Shelf price, no campaign."""

    campaign_name = "NONE"

    def _price_for(self, basket: Basket) -> Money:
        return basket.list_total


class StudentCheckout(Checkout):
    """Twenty percent off, for anybody who showed a student card."""

    campaign_name = "STUDENT"

    def _price_for(self, basket: Basket) -> Money:
        list_total = basket.list_total
        return list_total.percent_off(20) if basket.customer.is_student else list_total


class BlackFridayCheckout(Checkout):
    """Twenty-five percent off, or forty over a thousand lira."""

    campaign_name = "BLACK_FRIDAY"

    def _price_for(self, basket: Basket) -> Money:
        list_total = basket.list_total
        return (list_total.percent_off(40) if list_total >= Money("1000.00")
                else list_total.percent_off(25))


class Till:
    """What stage three costs when the store asks for the obvious thing.

    The store promised that each customer gets the best campaign they qualify for, and that
    the receipt says what it saved. Both need one basket priced more than one way. In
    `solution` that is a loop over rules. Here the campaign is the object's class, so to
    price a basket three ways you must create three checkouts. This class is the caller, so
    it must name every campaign class in the company.

    Look at the list. A new campaign now means an edit to this class too, and stage three
    was meant to stop that. The branch did not go away. It moved here and became a list of
    class names.
    """

    def __init__(self) -> None:
        # Every concrete campaign, named in the caller. GoF, p. 316: clients that choose an
        # algorithm this way depend on the class of every algorithm they might choose.
        self._every_campaign: list[Checkout] = [
            PlainCheckout(),
            StudentCheckout(),
            BlackFridayCheckout(),
        ]

    def best_for(self, basket: Basket) -> Receipt:
        """The best receipt this basket can get, and the campaign that gave it."""
        return min((checkout.ring(basket) for checkout in self._every_campaign),
                   key=lambda receipt: receipt.paid)

    @property
    def campaigns_named_here(self) -> int:
        """How many campaign classes this caller had to know to do that."""
        return len(self._every_campaign)


def stage_three() -> None:
    """Prices Ceyda's basket with the student campaign's own checkout class."""
    print("Stage three, a checkout class per campaign:")
    print(f"  {StudentCheckout().ring(sample_basket())}")


def best_campaign() -> None:
    """Marketing asks for the best campaign, and the till must name every checkout class."""
    till = Till()
    print(f"  Best for Ceyda: {till.best_for(sample_basket())}")
    print(f"  To choose, the till names {till.campaigns_named_here} checkout classes."
          " A new campaign is an edit to the till.")
