*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Decorator — the homework solutions

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Worked solutions for the three Decorator homework problems. Each one has a question about
the order of the decorators.

## The modules

| Module | Homework | What it shows |
|---|---|---|
| `invoice_pipeline` | 1 | Gzip, encryption, a header and a checksum around invoice bytes |
| `fee_engine` | 2 | Fees, VAT and discounts on one amount of money |
| `power_ups` | 3 | Effects on a fighter, and taking one off again |

## Homework 1 — an invoice pipeline

![An invoice pipeline](uml/Decorator%20-%20Invoice%20Pipeline%20(Homework)%20-%20Class%20Diagram.png)

`Pipeline` has `process` and `undo`, so each stage knows how to remove what it added, and the
chain that reads is the mirror of the chain that writes. Encrypted bytes do not compress:
compressing before encrypting sends far fewer bytes than encrypting before compressing. A
checksum covers only the bytes under it, so it goes outermost; a changed byte is then caught
on the way back. `Encrypted` is an exclusive-or with a key stream, not real encryption: it is
here because its output does not compress either.

## Homework 2 — a fee engine

![A fee engine](uml/Decorator%20-%20Fee%20Engine%20(Homework)%20-%20Class%20Diagram.png)

A basket of 100.00 with an 8% platform fee and a 2.50 transaction fee is 110.50. VAT is
charged on what the customer pays, so it goes outside a discount. With a 10.00 voucher the
two orders give 120.60 and 122.60: the difference, 2.00, is the VAT on the voucher. With a
10% discount both orders give 119.34 on this basket, because both adjustments multiply.
Each adjustment rounds to two places, half up, so on a small amount the two orders can
still differ: on 0.05 they give 0.06 and 0.05.

## Homework 3 — power-ups

![Power-ups](uml/Decorator%20-%20Power-Ups%20(Homework)%20-%20Class%20Diagram.png)

`DoubleDamage`, `Poison` and `Berserk` decorate a `Fighter` of damage 10. Doubled, poisoned
by 3 and doubled again, it hits for 34. `Berserk` returns a fixed number and never forwards,
so every effect under it is wasted. A decorator cannot be taken out of the middle of a chain,
so `EffectStack` keeps each effect as a recipe and builds the chain again on every call:
after the antidote the fighter hits for 40, and when the effects lapse, for 20 and then 10.
GoF consequence 1 (more flexibility than static inheritance), p. 178, says responsibilities
can be "added and removed at run-time simply by attaching and detaching them". Attaching
is simple here; detaching needs `EffectStack`.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `hw-invoice-pipeline` | `invoice_pipeline.two_orders` | The bytes sent in each order, and the round trip |
| `hw-fee-engine` | `fee_engine.two_kinds_of_discount` | The voucher and the percentage, each in both orders |
| `hw-power-ups` | `power_ups.grant_and_revoke` | Effects by hand, then granted, revoked and lapsed |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/decorator/test_homework.py
uv run python -m dev.kaldiroglu.decorator hw-fee-engine
```
