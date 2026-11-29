"""The homework: the invoice pipeline, the fee engine and the power-ups. Each has an order
question, and each run prints the answer.
"""

import inspect
from decimal import Decimal

import pytest
from printed import by

from dev.kaldiroglu.decorator.hw import fee_engine, invoice_pipeline, power_ups
from dev.kaldiroglu.decorator.hw.fee_engine import (
    BasketTotal,
    PlatformFee,
    PromotionalDiscount,
    ValueAddedTax,
    Voucher,
    subtotal,
)
from dev.kaldiroglu.decorator.hw.invoice_pipeline import (
    CUSTOMER_KEY,
    DIGEST_LENGTH,
    ChecksumError,
    Checksummed,
    Compressed,
    Encrypted,
    Pipeline,
    PlainInvoice,
    WithHeader,
    sample_invoice,
    sha256,
)
from dev.kaldiroglu.decorator.hw.power_ups import (
    Berserk,
    DoubleDamage,
    Effect,
    EffectStack,
    Fighter,
    Poison,
)

# Homework 1: the invoice pipeline

INVOICE = sample_invoice()


def header() -> Pipeline:
    return WithHeader(PlainInvoice(), "CUSTOMER 4417")


def test_the_read_chain_is_the_mirror_of_the_write_chain() -> None:
    """the chain runs backwards as the exact mirror of the chain that wrote it"""
    chain = Checksummed(Encrypted(Compressed(header()), CUSTOMER_KEY))

    assert chain.undo(chain.process(INVOICE)) == INVOICE


def test_encrypting_before_compressing_loses_the_compression() -> None:
    """encrypting before compressing throws the compression away"""
    compress_then_encrypt = len(Encrypted(Compressed(header()), CUSTOMER_KEY).process(INVOICE))
    encrypt_then_compress = len(Compressed(Encrypted(header(), CUSTOMER_KEY)).process(INVOICE))

    assert compress_then_encrypt < encrypt_then_compress
    assert encrypt_then_compress > len(INVOICE)
    assert compress_then_encrypt < len(INVOICE) // 4


def test_the_checksum_covers_only_the_bytes_under_it() -> None:
    """a checksum is worth having only over the bytes that travel"""
    sent = Checksummed(Compressed(header())).process(INVOICE)
    payload, carried = sent[:-DIGEST_LENGTH], sent[-DIGEST_LENGTH:]

    assert sha256(payload) == carried
    assert sha256(INVOICE) != carried


def test_a_changed_byte_is_caught_on_the_way_back() -> None:
    """a byte changed on the way is caught when the chain reads it back"""
    chain = Checksummed(Compressed(header()))
    sent = bytearray(chain.process(INVOICE))
    sent[10] ^= 0x01

    with pytest.raises(ChecksumError):
        chain.undo(bytes(sent))


def test_a_read_chain_that_is_not_the_mirror_fails() -> None:
    """reading with a chain that is not the mirror image fails loudly"""
    written = Compressed(header()).process(INVOICE)
    wrong_way_round = WithHeader(Compressed(PlainInvoice()), "CUSTOMER 4417")

    with pytest.raises(ValueError, match="header missing"):
        wrong_way_round.undo(written)


def test_the_plain_invoice_never_changed() -> None:
    """adding a stage never changed the invoice itself: two methods, and no data"""
    public = [name for name, _ in inspect.getmembers(PlainInvoice) if not name.startswith("_")]

    assert public == ["process", "undo"]
    assert vars(PlainInvoice()) == {}


# Homework 2: the fee engine


def test_the_fees_before_any_discount() -> None:
    """the fees before any discount: 100 + 8% + 2.50"""
    assert subtotal().amount == Decimal("110.50")


def test_a_voucher_makes_the_order_matter() -> None:
    """with a fixed voucher the order changes the total, by the VAT on the voucher"""
    lawful = ValueAddedTax(Voucher(subtotal(), "10.00"), "20").amount
    unlawful = Voucher(ValueAddedTax(subtotal(), "20"), "10.00").amount

    assert lawful == Decimal("120.60")    # (110.50 - 10.00) x 1.20
    assert unlawful == Decimal("122.60")  # 110.50 x 1.20 - 10.00
    assert unlawful - lawful == fee_engine.money(Decimal("10.00") * Decimal("0.20"))


def test_a_percentage_discount_agrees_on_this_basket() -> None:
    """with a percentage discount the two orders agree on this basket"""
    outside = ValueAddedTax(PromotionalDiscount(subtotal(), "10"), "20").amount
    inside = PromotionalDiscount(ValueAddedTax(subtotal(), "20"), "10").amount

    assert outside == inside == Decimal("119.34")


def test_rounding_at_each_step_can_part_the_two_orders() -> None:
    """both adjustments multiply, but each one rounds, so on a small amount the two orders
    differ by a kuruş"""
    outside = ValueAddedTax(PromotionalDiscount(BasketTotal("0.05"), "10"), "20").amount
    inside = PromotionalDiscount(ValueAddedTax(BasketTotal("0.05"), "20"), "10").amount

    assert (outside, inside) == (Decimal("0.06"), Decimal("0.05"))


def test_every_step_keeps_two_places() -> None:
    """money is kept to two places, half up, at every step"""
    assert PlatformFee(BasketTotal("0.01"), "8").amount.as_tuple().exponent == -2
    assert ValueAddedTax(BasketTotal("33.33"), "20").amount == Decimal("40.00")  # 39.996
    assert ValueAddedTax(BasketTotal("0.025"), "0").amount == Decimal("0.03")  # half up


def test_a_voucher_stops_at_zero() -> None:
    """a voucher cannot make a charge negative"""
    assert Voucher(BasketTotal("5.00"), "10.00").amount == Decimal("0.00")


# Homework 3: the power-ups


def fighter() -> Fighter:
    return Fighter(10)


def three_effects() -> EffectStack:
    return (EffectStack(fighter())
            .grant(Effect.double_damage("battle cry", 5))
            .grant(Effect.poison("venom", 3, 3))
            .grant(Effect.double_damage("rage", 8)))


def test_effects_stack_and_repeat() -> None:
    """effects stack, and the same effect can be granted twice"""
    assert fighter().damage == 10
    assert DoubleDamage(fighter()).damage == 20
    assert DoubleDamage(DoubleDamage(fighter())).damage == 40
    assert DoubleDamage(Poison(DoubleDamage(fighter()), 3)).damage == 34


def test_poison_stops_at_zero() -> None:
    """poison never takes damage below zero"""
    assert Poison(fighter(), 99).damage == 0


def test_berserk_ignores_what_is_under_it() -> None:
    """a decorator may forward zero times, and then everything under it is wasted"""
    buffed = DoubleDamage(DoubleDamage(fighter()))

    assert buffed.damage == 40
    assert Berserk(buffed, 25).damage == 25


def test_the_stack_builds_the_hand_built_chain() -> None:
    """EffectStack builds the same chain as one built by hand"""
    assert three_effects().damage == DoubleDamage(Poison(DoubleDamage(fighter()), 3)).damage == 34


def test_an_effect_can_be_taken_from_the_middle() -> None:
    """an effect can be revoked from the middle, which the chain itself cannot do"""
    stack = three_effects()

    assert stack.revoke("venom")
    assert stack.damage == 40
    assert stack.active_effects == ("battle cry", "rage")
    assert not stack.revoke("venom")  # gone, and saying so is not an error


def test_effects_lapse_as_the_fight_moves_on() -> None:
    """effects lapse when the fight moves on"""
    stack = (EffectStack(fighter())
             .grant(Effect.double_damage("battle cry", 5))
             .grant(Effect.double_damage("rage", 8)))

    assert stack.damage == 40
    stack.advance(6)  # battle cry lapses at tick 5
    assert (stack.active_effects, stack.damage) == (("rage",), 20)
    stack.advance(3)  # rage lapses at tick 8
    assert (stack.active_effects, stack.damage) == ((), 10)


def test_the_chain_is_built_again_and_never_changed() -> None:
    """the price of being able to revoke is a new chain every time; no decorator lets its
    component be replaced"""
    stack = EffectStack(fighter()).grant(Effect.double_damage("rage", 9))
    chain = stack.chain()

    assert stack.chain() is not stack.chain()
    assert stack.chain().damage == stack.chain().damage
    assert isinstance(chain, DoubleDamage)
    with pytest.raises(AttributeError):
        chain.component = fighter()  # type: ignore[misc]


# What the runs print


def test_invoice_pipeline_two_orders_prints_the_slide() -> None:
    """the sizes of the two orders, and the round trip"""
    assert by(invoice_pipeline.two_orders) == [
        "plain invoice                          1964 bytes",
        "compress, then encrypt                 225 bytes",
        "encrypt, then compress                 2033 bytes",
        "cost of getting the order wrong        1808 bytes",
        "",
        "Encrypted bytes are high-entropy, so compressing them afterwards",
        "achieves nothing. The type checker has no opinion about this.",
        "",
        "round trip through the mirror chain:  byte-identical",
    ]


def test_fee_engine_two_kinds_of_discount_prints_the_slide() -> None:
    """the voucher and the percentage, each in both orders"""
    assert by(fee_engine.two_kinds_of_discount) == [
        "basket                                  100.00",
        "after platform fee and transaction fee  110.50",
        "",
        "VOUCHER — a fixed amount off",
        "  VAT outside the voucher   (lawful)    120.60",
        "  VAT inside the voucher    (not)       122.60",
        "  difference                            2.00   <- the VAT on the voucher itself",
        "",
        "PERCENTAGE — 10% off",
        "  VAT outside the discount              119.34",
        "  VAT inside the discount               119.34",
        "  difference                            0.00   <- none: both are multiplications",
        "",
        "The lesson is not 'order always matters'. It is that order is a",
        "question you must ask of each pair — and that when it does matter,",
        "a developer choosing a line of code chose the company's tax position.",
    ]


def test_power_ups_grant_and_revoke_prints_the_slide() -> None:
    """effects by hand, then granted, revoked and lapsed"""
    assert by(power_ups.grant_and_revoke) == [
        "fighter                                    10",
        "double, poisoned, doubled again            34",
        "  ... and there is no way to cure the poison in that chain.",
        "",
        "same three effects, via EffectStack         34",
        "active                                     [battle cry, venom, rage]",
        "after an antidote                          40",
        "active                                     [battle cry, rage]",
        "six ticks later, battle cry has lapsed     20",
        "active                                     [rage]",
        "",
        "Every call to chain() builds new objects: True",
        "Attaching is simple. Detaching costs you EffectStack.",
    ]
