*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-27*

# Strategy — checkout campaign pricing

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A retailer's till. The campaign changes every Thursday, people who do not write code decide
it, and the receipt must name the campaign that ran and say what it saved.

## The modules

| Module | What is in it |
|---|---|
| `domain.py` | `Money`, `Customer`, `Line`, `Basket`, `Receipt`, and `sample_basket()`. Knows nothing about campaigns. |
| `strings.py` | Stage one: `SwitchingCheckout`, a `match` over a campaign string. |
| `enum_switch.py` | Stage two: the `Campaign` enum and `EnumCheckout`. |
| `subclasses.py` | Stage three: `Checkout` and one subclass per campaign, then `Till`, the caller that must name them all. |
| `solution.py` | The pattern: the `PricingRule` protocol, four rules, `Checkout`, `CampaignBook`, and `sample_campaign_book()`. |

`Money` reads as arithmetic: `Money("400.00") * 3`, `list_total - free`, and
`list_total >= Money("1000.00")`. It holds `Decimal`, two places, rounded half up.

![The three designs without the pattern](uml/Strategy%20-%20Pricing%20(Problem)%20-%20Class%20Diagram.png)

## The three designs without the pattern

Each is better than the one before, and each fails in a new way.

**Stage one — `SwitchingCheckout`.** One method, a `case` per campaign, and the campaign
arrives as a `str`. It prices correctly. To add the staff discount, you edit a method that
already works for four other campaigns. No rule can be tested on its own, and a typo in the
campaign name fails only at run time.

**Stage two — `EnumCheckout` and `Campaign`.** The codes become an `Enum`. The `match`
statement has one case per member and no wildcard case, so a type checker that checks for
missing cases (pyright, with `reportMatchNotExhaustive` on) can name the campaign that has
no case. Stage one had no such check. A campaign is still two edits, the till still knows
every rule the company has ever run, and nothing outside the module can add one.

**Stage three — `Checkout` and its subclasses.** One class per campaign. Each rule can be
read and tested on its own, and a new campaign is a new class. This is where a careful team
arrives.

**Then the problem — `Till`.** The store asks for the obvious thing: give the customer the
best campaign they qualify for. That needs one basket priced several ways, and at stage
three the campaign is the object's class. So the caller creates one checkout per campaign
and must name every campaign class in the company to do it. The branch did not go away at
stage three. It moved into the caller and became a list of class names.

## The solution

![The pattern](uml/Strategy%20-%20Pricing%20(Solution)%20-%20Class%20Diagram.png)

`PricingRule` is a `typing.Protocol` with two members, and both are about the algorithm:
`name` and `price_for(basket)`. A rule does not inherit from it. Any object with a `name`
and a `price_for` method is a rule, so a new campaign is one small class and nothing else.
A rule is given a basket and answers what it charges. It never asks who is calling, never
decides whether it should be the rule in use, and never touches a receipt.

`Checkout` is a dataclass with one field, `rule`. It has no `match` statement and no
`isinstance` call, and `till.rule = PercentageOff.student()` gives the same till another
campaign. A test removes the comments and docstrings and checks this, because the class
documents what it does not do, and a plain search would match its own docstring.

`CampaignBook` answers GoF implementation issue 1 (who chooses the strategy): something
must decide which strategy is in use, and it should be neither the strategies nor the
context. `best_for` is `min(rules, key=...)`, so on a tie the rule added first wins.

Four classes cover five campaigns, because `PercentageOff` is one class used twice. A rule
with parameters is one class, not one class per parameter.

## One run per slide

Each run prints only what its slide shows. The runner is
`python -m dev.kaldiroglu.strategy <run-name>`.

| Run name | Function | What it prints |
|---|---|---|
| `pricing-problem-stage-one` | `strings.stage_one` | Four campaigns priced by the string `match`, then the typo `BLACK_FRIDAY` failing at run time |
| `pricing-problem-stage-two` | `enum_switch.stage_two` | The student price from the enum `match` |
| `pricing-problem-stage-three` | `subclasses.stage_three` | The student price from `StudentCheckout` |
| `pricing-problem-best-campaign` | `subclasses.best_campaign` | The best campaign for Ceyda, and the three checkout classes the till names to find it |
| `pricing-quote-all` | `solution.quote_all` | One receipt for each of the five rules |
| `pricing-best-rule` | `solution.best_rule` | The receipt of the rule `CampaignBook` chooses |
| `pricing-change-rule` | `solution.change_rule` | The receipt after the same till is given another rule |

## Numbers on the slides

Every figure the course quotes is asserted in `tests/strategy/test_pricing_problem.py` and
`tests/strategy/test_pricing_solution.py`:

| Claim | Test |
|---|---|
| All three designs without the pattern price the same | `test_all_three_agree` |
| Five campaigns, one method | `test_every_campaign_is_a_branch` |
| Stage three's caller names three campaign classes | `test_the_reversal` |
| One till prices one basket five ways | `test_one_till_every_campaign` |
| A new campaign is one class and wins on the day | `test_adding_a_campaign_costs_one_class` |
| The context has no branch over campaigns | `test_no_branch_in_the_context` |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/strategy/test_pricing_problem.py tests/strategy/test_pricing_solution.py

# the three designs and the request, one slide at a time
uv run python -m dev.kaldiroglu.strategy pricing-problem-stage-one
uv run python -m dev.kaldiroglu.strategy pricing-problem-stage-two
uv run python -m dev.kaldiroglu.strategy pricing-problem-stage-three
uv run python -m dev.kaldiroglu.strategy pricing-problem-best-campaign

# the pattern
uv run python -m dev.kaldiroglu.strategy pricing-quote-all
uv run python -m dev.kaldiroglu.strategy pricing-best-rule
uv run python -m dev.kaldiroglu.strategy pricing-change-rule
```
