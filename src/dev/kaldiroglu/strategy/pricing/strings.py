"""Stage one: the campaign arrives as a string, and a typo fails only at run time."""

from dev.kaldiroglu.strategy.pricing.domain import Basket, Money, Receipt, sample_basket


class SwitchingCheckout:
    """Stage one: one method, and a branch per campaign.

    This is the till after the third campaign, written by a team with no time to think. It
    works. Every price it gives is correct, and for one or two campaigns it is the clearest
    code in the file.

    What it costs:

    - Every campaign is a branch, and all the branches are in one method. To add the staff
      discount, you edit a method that already works for four other campaigns. Nothing
      checks the campaign before the program runs, because it arrives as a `str`.
    - No rule can be tested on its own. To check the Black Friday tier, you build a basket,
      call the till, and hope that nothing above the branch changed the result.
    - The rules are spread out. The 1000-lira threshold is written inside the branch that
      uses it, and nowhere else.
    """

    def ring(self, basket: Basket, campaign: str) -> Receipt:
        list_total = basket.list_total
        match campaign:
            case "NONE":
                paid = list_total
            case "STUDENT":
                paid = list_total.percent_off(20) if basket.customer.is_student else list_total
            case "STAFF":
                paid = list_total.percent_off(30) if basket.customer.is_staff else list_total
            case "BLACKFRIDAY":
                paid = (list_total.percent_off(40) if list_total >= Money("1000.00")
                        else list_total.percent_off(25))
            case "BUY2GET1":
                free = sum((line.unit_price * (line.quantity // 3)
                            for line in basket.in_category("book")), Money())
                paid = list_total - free
            case _:
                raise ValueError(f"unknown campaign: {campaign}")
        return Receipt(campaign, list_total, paid)


def stage_one() -> None:
    """Prices Ceyda's basket under four campaign strings, then shows a typo failing."""
    basket = sample_basket()
    till = SwitchingCheckout()
    print("Stage one, a switch on a string:")
    for campaign in ["NONE", "STUDENT", "BLACKFRIDAY", "BUY2GET1"]:
        print(f"  {till.ring(basket, campaign)}")
    try:
        till.ring(basket, "BLACK_FRIDAY")
    except ValueError as error:
        print(f"  A typo runs and fails only when that branch is reached: {error}")
