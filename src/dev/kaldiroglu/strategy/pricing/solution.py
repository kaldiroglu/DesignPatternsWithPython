"""The pattern: a checkout that holds a pricing rule, and a campaign book that chooses one.

GoF roles: `PricingRule` is the Strategy, the four rule classes are ConcreteStrategies,
and `Checkout` is the Context.
"""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Protocol, Self, runtime_checkable

from dev.kaldiroglu.strategy.pricing.domain import Basket, Money, Receipt, sample_basket


@runtime_checkable
class PricingRule(Protocol):
    """The Strategy: one way of pricing a basket.

    GoF, p. 315: "Define a family of algorithms, encapsulate each one, and make them
    interchangeable. Strategy lets the algorithm vary independently from clients that use
    it."

    Two members, and both are about the algorithm, not about the till. A rule is given a
    basket and answers what it charges. It never asks who is calling, never decides whether
    it should be the rule in use, and never touches a receipt. So one rule can be read on its
    own and tested without a checkout.

    This is a protocol, so a rule does not inherit from it. Any object with a `name` and a
    `price_for` method is a rule.

    Some members are not here: no `applies_to`, no `priority`, no `is_better_than`.
    Choosing among rules is not a rule's job. If a rule ranks itself against the others,
    every rule must know every other rule.
    """

    @property
    def name(self) -> str:
        """What to print above the total."""
        ...

    def price_for(self, basket: Basket) -> Money:
        """What this rule charges for the basket, whatever the shelf prices add up to."""
        ...


class ShelfPrice:
    """A ConcreteStrategy: charge the price on the shelf label.

    Every receipt is measured against this rule, and it is why "no campaign" needs no
    special case in `Checkout`. GoF list this as an implementation issue (p. 319): with no
    strategy object, every client must check for `None`. So having no campaign is itself a
    campaign.
    """

    name = "NONE"

    def price_for(self, basket: Basket) -> Money:
        return basket.list_total


@dataclass(frozen=True)
class PercentageOff:
    """A ConcreteStrategy that covers several campaigns: a flat percentage off, for whoever
    qualifies.

    The student and staff campaigns are this class twice, with different numbers. A rule
    with parameters is one class, not one class per parameter, and the till cannot tell the
    difference either way.
    """

    name: str
    percent: int
    qualifies: Callable[[Basket], bool]

    @classmethod
    def student(cls) -> Self:
        return cls("STUDENT", 20, lambda basket: basket.customer.is_student)

    @classmethod
    def staff(cls) -> Self:
        return cls("STAFF", 30, lambda basket: basket.customer.is_staff)

    def price_for(self, basket: Basket) -> Money:
        list_total = basket.list_total
        return list_total.percent_off(self.percent) if self.qualifies(basket) else list_total


@dataclass(frozen=True)
class TieredPercentageOff:
    """A ConcreteStrategy with a threshold: more off once the basket is big enough.

    In the designs without the pattern, the 1000-lira figure was written inside a branch, in
    each of the three designs. Here it exists once, in the object it belongs to, and a test
    can read it.
    """

    name: str
    threshold: Money
    below_percent: int
    at_or_above_percent: int

    @classmethod
    def black_friday(cls) -> Self:
        return cls("BLACK_FRIDAY", Money("1000.00"), 25, 40)

    def price_for(self, basket: Basket) -> Money:
        list_total = basket.list_total
        percent = (self.at_or_above_percent if list_total >= self.threshold
                   else self.below_percent)
        return list_total.percent_off(percent)


@dataclass(frozen=True)
class CheapestOfEveryThird:
    """A ConcreteStrategy that is not a percentage at all: buy two, get the third free.

    This rule shows that the protocol is about an algorithm, not about a discount rate. It
    walks the basket, groups by category, and takes off the cheapest of every third item.
    This arithmetic has nothing in common with the other rules. If the protocol had been
    `percent_off() -> int`, this campaign could not have been written.
    """

    category: str
    name = "BUY_TWO_GET_ONE"

    def price_for(self, basket: Basket) -> Money:
        free = sum((line.unit_price * (line.quantity // 3)
                    for line in basket.in_category(self.category)), Money())
        return basket.list_total - free


@dataclass
class Checkout:
    """The Context: a till that holds a rule and does not know which one.

    One field, and it is the whole pattern. The till does not inherit from a campaign and
    has no branch over campaigns. It is given a rule and asks it for a price. GoF, p. 316:
    the context forwards requests from its clients to its strategy, and clients usually give
    the context the strategy they want.

    The rule can be replaced on a till that already exists: `till.rule = PercentageOff.student()`.
    Stage three could not do that: there the campaign was the object's class, so the
    Thursday change needed a different object and a caller that named it.
    """

    rule: PricingRule

    def ring(self, basket: Basket) -> Receipt:
        """Price one basket and return the receipt.

        This method has no match statement, no type test, and no campaign name. The saving
        is the shelf price minus what the rule charged, so the receipt's promise costs
        nothing to keep.
        """
        return Receipt(self.rule.name, basket.list_total, self.rule.price_for(basket))


class CampaignBook:
    """Every campaign the store runs today, and the answer stage three could not give:
    which of them is best for this basket?

    Compare it with `subclasses.Till`. That class had to name each campaign's class to price
    a basket several ways. This one holds `PricingRule` objects and names none of them. The
    rules are passed in, so a campaign added on Thursday is one line of setup, not an edit
    here.

    This class also answers GoF implementation issue 1 (p. 319): something must decide which
    strategy is in use, and it should be neither the strategies nor the context. Here it is a
    small object whose only job is choosing.
    """

    def __init__(self, *rules: PricingRule) -> None:
        self._rules = list(rules)

    def add(self, rule: PricingRule) -> Self:
        """Adding a campaign is one call, and no rule or till is changed."""
        self._rules.append(rule)
        return self

    def __len__(self) -> int:
        return len(self._rules)

    def __iter__(self) -> Iterator[PricingRule]:
        return iter(self._rules)

    def best_for(self, basket: Basket) -> PricingRule:
        """The rule that charges this basket least. On a tie, the rule added first wins."""
        return min(self._rules, key=lambda rule: rule.price_for(basket))

    def quote_all(self, basket: Basket) -> list[Receipt]:
        """What every campaign would charge, for the "you could have saved more" panel."""
        till = Checkout(self._rules[0])
        quotes = []
        for rule in self._rules:
            till.rule = rule  # one till, every campaign
            quotes.append(till.ring(basket))
        return quotes


def sample_campaign_book() -> CampaignBook:
    """Today's five campaigns. This is the one place that names the concrete rules."""
    return CampaignBook(
        ShelfPrice(),
        PercentageOff.student(),
        PercentageOff.staff(),
        TieredPercentageOff.black_friday(),
        CheapestOfEveryThird("book"),
    )


def quote_all() -> None:
    """One till prices one basket with all five rules."""
    basket = sample_basket()
    today = sample_campaign_book()
    print(f"One till, {len(today)} rules, one basket:")
    for receipt in today.quote_all(basket):
        print(f"  {receipt}")


def best_rule() -> None:
    """The campaign book chooses the best rule, and the till uses it."""
    basket = sample_basket()
    till = Checkout(sample_campaign_book().best_for(basket))
    print("The till takes the best rule. Receipt:")
    print(f"  {till.ring(basket)}")


def change_rule() -> None:
    """The rule is a field, so the same till can be given another rule while it runs."""
    basket = sample_basket()
    till = Checkout(sample_campaign_book().best_for(basket))
    till.rule = PercentageOff.student()
    print("The same till, given another rule while it runs:")
    print(f"  {till.ring(basket)}")
