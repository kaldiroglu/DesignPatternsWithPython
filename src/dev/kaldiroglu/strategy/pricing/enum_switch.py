"""Stage two: the campaign codes become an enum, and a match statement has one case for each."""

from enum import Enum, auto

from dev.kaldiroglu.strategy.pricing.domain import Basket, Money, Receipt, sample_basket


class Campaign(Enum):
    """Stage two, part one: the campaign codes become an enum.

    This is better than the strings in `SwitchingCheckout`. A misspelled member name is an
    error a type checker reports before the program runs, and the list of campaigns is
    written in one place.
    """

    NONE = auto()
    STUDENT = auto()
    STAFF = auto()
    BLACK_FRIDAY = auto()
    BUY_TWO_GET_ONE = auto()


class EnumCheckout:
    """Stage two: the same branches, over an enum that a type checker can check.

    This is better than stage one. The match statement has one case per member of
    `Campaign` and no wildcard case. When a member is added, a type checker that checks
    match statements for missing cases (pyright, with `reportMatchNotExhaustive` on) reports
    this method until the new case is written. Stage one had no such check.

    What it still costs:

    - A campaign is still two edits: one in the enum, one here. Only the type checker keeps
      them in step.
    - The pricing logic and the list of campaigns are in the same class. The till knows
      every rule the company has ever run, so this is the code that changes every Thursday.
    - Nothing outside this module can add a campaign. Marketing cannot, a test cannot, and a
      regional store cannot. Every new rule is a new release.
    """

    def ring(self, basket: Basket, campaign: Campaign) -> Receipt:
        list_total = basket.list_total
        match campaign:
            case Campaign.NONE:
                paid = list_total
            case Campaign.STUDENT:
                paid = list_total.percent_off(20) if basket.customer.is_student else list_total
            case Campaign.STAFF:
                paid = list_total.percent_off(30) if basket.customer.is_staff else list_total
            case Campaign.BLACK_FRIDAY:
                paid = (list_total.percent_off(40) if list_total >= Money("1000.00")
                        else list_total.percent_off(25))
            case Campaign.BUY_TWO_GET_ONE:
                free = sum((line.unit_price * (line.quantity // 3)
                            for line in basket.in_category("book")), Money())
                paid = list_total - free
        return Receipt(campaign.name, list_total, paid)


def stage_two() -> None:
    """Prices Ceyda's basket under the student campaign, chosen from the enum."""
    print("Stage two, a switch on an enum:")
    print(f"  {EnumCheckout().ring(sample_basket(), Campaign.STUDENT)}")
