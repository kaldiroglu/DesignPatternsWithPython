"""The pattern applied to the basket the designs without it priced, and the operations they
could not perform. Every figure the slides quote is counted here, not written down.
"""

from typing import get_protocol_members, get_type_hints

from printed import by, code_of, tidy_code_of

from dev.kaldiroglu.strategy.pricing import solution
from dev.kaldiroglu.strategy.pricing.domain import Basket, Customer, Line, Money, sample_basket
from dev.kaldiroglu.strategy.pricing.solution import (
    CheapestOfEveryThird,
    Checkout,
    PercentageOff,
    PricingRule,
    ShelfPrice,
    TieredPercentageOff,
    sample_campaign_book,
)


def test_the_same_prices() -> None:
    """every rule prices the basket the designs without the pattern priced, to the lira"""
    basket = sample_basket()

    assert ShelfPrice().price_for(basket) == Money("1200.00")
    assert PercentageOff.student().price_for(basket) == Money("960.00")
    assert TieredPercentageOff.black_friday().price_for(basket) == Money("720.00")
    assert CheapestOfEveryThird("book").price_for(basket) == Money("800.00")


def test_a_rule_needs_no_context() -> None:
    """a rule is testable without a till, because it is handed a basket and nothing else"""
    rule = TieredPercentageOff.black_friday()

    small = Basket(Customer("Bora"), [Line("mug", "kitchen", Money("100.00"), 2)])
    large = Basket(Customer("Bora"), [Line("kettle", "kitchen", Money("600.00"), 2)])

    assert rule.threshold == Money("1000.00")
    assert rule.price_for(small) == Money("150.00")  # under the threshold: 25%
    assert rule.price_for(large) == Money("720.00")  # at or over it: 40%


def test_the_rule_is_a_field() -> None:
    """the rule can be replaced on a till that already exists"""
    till = Checkout(ShelfPrice())
    basket = sample_basket()
    assert till.ring(basket).paid == Money("1200.00")

    till.rule = PercentageOff.student()  # the same till, Thursday morning

    assert till.rule.name == "STUDENT"
    assert till.ring(basket).paid == Money("960.00")


def test_the_receipt_promise() -> None:
    """the receipt's promise costs nothing: the saving is a subtraction"""
    receipt = Checkout(TieredPercentageOff.black_friday()).ring(sample_basket())

    assert receipt.campaign == "BLACK_FRIDAY"
    assert receipt.list_total == Money("1200.00")
    assert receipt.paid == Money("720.00")
    assert receipt.saved == Money("480.00")


def test_one_till_every_campaign() -> None:
    """one till prices one basket five ways, and names no campaign class to do it"""
    quotes = sample_campaign_book().quote_all(sample_basket())

    assert len(quotes) == 5
    assert [quote.campaign for quote in quotes] == [
        "NONE", "STUDENT", "STAFF", "BLACK_FRIDAY", "BUY_TWO_GET_ONE"]

    # The staff rule does not apply to a student, so it charges shelf price. A rule that
    # does not fit is not an exception; it is a rule that takes nothing off.
    staff = next(quote for quote in quotes if quote.campaign == "STAFF")
    assert staff.paid == Money("1200.00")


def test_the_best_of_them() -> None:
    """the best campaign is chosen at run time, from a list handed in"""
    assert sample_campaign_book().best_for(sample_basket()).name == "BLACK_FRIDAY"

    # Under the threshold, Black Friday drops to 25%, and a rule that is not a percentage
    # wins: three books at 300 is 900, and one of them comes off.
    three_books = Basket(Customer("Ceyda", is_student=True),
                         [Line("poetry", "book", Money("300.00"), 3)])
    assert TieredPercentageOff.black_friday().price_for(three_books) == Money("675.00")
    assert CheapestOfEveryThird("book").price_for(three_books) == Money("600.00")
    assert sample_campaign_book().best_for(three_books).name == "BUY_TWO_GET_ONE"


def test_adding_a_campaign_costs_one_class() -> None:
    """a new campaign is one class, and nothing already written is touched"""

    # The whole of a new campaign, written here. No rule, no till and no book is edited,
    # and the class inherits from nothing: having a name and price_for makes it a rule.
    class NewYear:
        name = "NEW_YEAR"

        def price_for(self, basket: Basket) -> Money:
            return basket.list_total - Money("500.00")

    new_year = NewYear()
    book = sample_campaign_book().add(new_year)
    assert isinstance(new_year, PricingRule)
    assert len(book) == 6
    assert new_year.price_for(sample_basket()) == Money("700.00")

    # And it wins, by twenty lira over Black Friday's 720. The best rule is decided by
    # arithmetic on the day, not by a rank written into the rules.
    assert book.best_for(sample_basket()).name == "NEW_YEAR"


def test_no_branch_in_the_context() -> None:
    """the context asks the rule and never asks which rule it is holding"""
    # Comments and docstrings out first. This class documents what it does not do, so a
    # plain search over its source matches its own docstring and proves nothing.
    code = code_of(Checkout)

    assert "isinstance" not in code, "the context must not test the strategy's type"
    assert "match " not in code, "nor branch over a campaign"
    assert "STUDENT" not in code, "nor name one"
    assert "self.rule.price_for(" in tidy_code_of(Checkout), "it asks the rule, and that is all"


def test_the_arithmetic() -> None:
    """five rules carry the campaigns, and the protocol has two members"""
    today = sample_campaign_book()

    assert all(isinstance(rule, PricingRule) for rule in today)
    assert get_protocol_members(PricingRule) == {"name", "price_for"}

    # Four classes cover five campaigns, because PercentageOff is one class used twice.
    assert len({type(rule) for rule in today}) == 4
    assert len(today) == 5


def test_null_is_not_a_campaign() -> None:
    """no campaign means the ShelfPrice rule, not None"""
    # The type hint is PricingRule, not PricingRule | None, so a type checker refuses None.
    assert get_type_hints(Checkout)["rule"] is PricingRule

    receipt = Checkout(ShelfPrice()).ring(sample_basket())
    assert receipt.campaign == "NONE"
    assert receipt.paid == Money("1200.00")
    assert receipt.saved == Money()


def test_quote_all_main_prints_five_receipts() -> None:
    """the quote-all run prints one receipt for each of the five rules"""
    assert by(solution.quote_all) == [
        "One till, 5 rules, one basket:",
        "  NONE                   list  1200.00   paid  1200.00   saved     0.00",
        "  STUDENT                list  1200.00   paid   960.00   saved   240.00",
        "  STAFF                  list  1200.00   paid  1200.00   saved     0.00",
        "  BLACK_FRIDAY           list  1200.00   paid   720.00   saved   480.00",
        "  BUY_TWO_GET_ONE        list  1200.00   paid   800.00   saved   400.00",
    ]


def test_best_rule_main_prints_the_best_receipt() -> None:
    """the best-rule run prints the receipt of the best rule"""
    assert by(solution.best_rule) == [
        "The till takes the best rule. Receipt:",
        "  BLACK_FRIDAY           list  1200.00   paid   720.00   saved   480.00",
    ]


def test_change_rule_main_prints_the_new_rule() -> None:
    """the change-rule run prints the receipt after the till is given another rule"""
    assert by(solution.change_rule) == [
        "The same till, given another rule while it runs:",
        "  STUDENT                list  1200.00   paid   960.00   saved   240.00",
    ]
