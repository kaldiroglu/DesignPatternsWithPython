"""The three designs without the pattern, and what each one costs.

All three price correctly, which is why they are worth teaching. So every figure the slides
quote about them is measured here, not stated in prose.
"""

import inspect

import pytest
from printed import by, count_of, tidy_code_of

from dev.kaldiroglu.strategy.pricing import enum_switch, strings, subclasses
from dev.kaldiroglu.strategy.pricing.domain import Money, sample_basket
from dev.kaldiroglu.strategy.pricing.enum_switch import Campaign, EnumCheckout
from dev.kaldiroglu.strategy.pricing.strings import SwitchingCheckout
from dev.kaldiroglu.strategy.pricing.subclasses import (
    BlackFridayCheckout,
    Checkout,
    StudentCheckout,
    Till,
)

# ----------------------------------------------------- stage one: a branch per campaign


def test_the_switch_works() -> None:
    """switch: it prices correctly, which is why nobody rewrites it"""
    till = SwitchingCheckout()
    basket = sample_basket()

    assert till.ring(basket, "NONE").paid == Money("1200.00")
    assert till.ring(basket, "STUDENT").paid == Money("960.00")
    assert till.ring(basket, "BLACKFRIDAY").paid == Money("720.00")
    assert till.ring(basket, "BUY2GET1").paid == Money("800.00")


def test_the_campaign_is_unchecked() -> None:
    """switch: the campaign is a string, so a typo is a run-time failure"""
    with pytest.raises(ValueError, match="unknown campaign: BLACK_FRIDAY"):
        SwitchingCheckout().ring(sample_basket(), "BLACK_FRIDAY")


def test_every_campaign_is_a_branch() -> None:
    """switch: five campaigns, one method, and the threshold written where it is used"""
    code = tidy_code_of(SwitchingCheckout)

    assert count_of(code, 'case "') == 5, "campaigns, each a branch in one method"
    assert count_of(code, "def ") == 1, "and all of them in a single method"
    assert "1000.00" in code, "the threshold is written inside the branch that uses it"


# -------------------------------------------------------- stage two: the enum is checked


def test_the_enum_works() -> None:
    """enum: the same prices, and now a type checker checks the campaign"""
    till = EnumCheckout()
    basket = sample_basket()

    assert till.ring(basket, Campaign.STUDENT).paid == Money("960.00")
    assert till.ring(basket, Campaign.BLACK_FRIDAY).paid == Money("720.00")
    assert len(Campaign) == 5


def test_a_campaign_is_two_edits() -> None:
    """enum: a campaign is still two edits, in two classes that only a type checker joins"""
    code = tidy_code_of(EnumCheckout)

    # One case per member, and no wildcard case: when a member is added, a type checker
    # that checks for missing cases reports this method until somebody writes the branch.
    assert count_of(code, "case Campaign.") == len(Campaign)
    assert count_of(code, "case _") == 0, "no wildcard, so a missing case can be reported"


# ---------------------------------------------------- stage three: a class per campaign


def test_a_class_per_campaign() -> None:
    """subclass: each rule is its own class, readable and testable on its own"""
    basket = sample_basket()

    assert StudentCheckout().ring(basket).paid == Money("960.00")
    assert BlackFridayCheckout().ring(basket).paid == Money("720.00")
    assert inspect.isabstract(Checkout)


def test_the_reversal() -> None:
    """subclass: the till IS its campaign, so choosing costs the caller every class name"""
    till = Till()
    best = till.best_for(sample_basket())

    # It works: the customer gets the better of the campaigns.
    assert best.campaign == "BLACK_FRIDAY"
    assert best.paid == Money("720.00")
    assert best.saved == Money("480.00")

    # And this is what it cost. The branch did not disappear at stage three; it moved into
    # the caller and became a list of class names. Adding a campaign edits Till.
    assert till.campaigns_named_here == 3

    # Nothing changes a checkout's campaign, because the campaign is the object's class.
    # There is no setter and no `rule` attribute to replace.
    assert not any(name.startswith("set_") for name in dir(Checkout))
    assert not hasattr(StudentCheckout(), "rule")
    assert type(StudentCheckout()) is not type(BlackFridayCheckout())


def test_all_three_agree() -> None:
    """all three designs put the same price on the same basket"""
    basket = sample_basket()
    student_price = {
        SwitchingCheckout().ring(basket, "STUDENT").paid,
        EnumCheckout().ring(basket, Campaign.STUDENT).paid,
        StudentCheckout().ring(basket).paid,
    }

    assert len(student_price) == 1, "they differ in design, not in what the customer pays"


# ------------------------------------------------------------------- what the runs print


def test_stage_one_main_prints_the_string_switch() -> None:
    """stage one's run prints the four campaigns and the typo that fails at run time"""
    assert by(strings.stage_one) == [
        "Stage one, a switch on a string:",
        "  NONE                   list  1200.00   paid  1200.00   saved     0.00",
        "  STUDENT                list  1200.00   paid   960.00   saved   240.00",
        "  BLACKFRIDAY            list  1200.00   paid   720.00   saved   480.00",
        "  BUY2GET1               list  1200.00   paid   800.00   saved   400.00",
        "  A typo runs and fails only when that branch is reached: unknown campaign: BLACK_FRIDAY",
    ]


def test_stage_two_main_prints_the_enum_switch() -> None:
    """stage two's run prints the student price from the enum switch"""
    assert by(enum_switch.stage_two) == [
        "Stage two, a switch on an enum:",
        "  STUDENT                list  1200.00   paid   960.00   saved   240.00",
    ]


def test_stage_three_main_prints_one_checkout_class() -> None:
    """stage three's run prints the student price from its own checkout class"""
    assert by(subclasses.stage_three) == [
        "Stage three, a checkout class per campaign:",
        "  STUDENT                list  1200.00   paid   960.00   saved   240.00",
    ]


def test_best_campaign_main_prints_the_tills_choice() -> None:
    """the best-campaign run prints the best campaign and the three classes the till names"""
    assert by(subclasses.best_campaign) == [
        "  Best for Ceyda: BLACK_FRIDAY           list  1200.00   paid   720.00   saved   480.00",
        "  To choose, the till names 3 checkout classes. A new campaign is an edit to the till.",
    ]
