*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Chain of Responsibility — a call center

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Customers call a call center. Every call reaches the first desk. A desk answers the
customers it serves and passes the others to the next desk: standard, then gold, then VIP.
A higher desk also serves lower customers: the gold desk serves gold and standard
customers, and the VIP desk serves VIP, gold and standard customers. So more than one desk
may answer a call, and each customer is answered by the first desk in the chain that serves
them. The order of the desks decides which desk that is.

Everything is in one module, `desks.py`.

![The call center](uml/Chain%20of%20Responsibility%20-%20Call%20Center%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `CallTaker` | Handler | Holds the next desk; `_pass_on` gives the customer to it |
| `StandardCallTaker`, `GoldCallTaker`, `VipCallTaker` | ConcreteHandler | Serve the customers they know, and pass on the others |
| `StandardCustomer`, `GoldCustomer`, `VipCustomer` | The request | Ask a question and receive an answer |
| `standard_first()` | Client | Builds the chain standard, gold, VIP |

**The base class passes on, and handles the end of the chain.** `CallTaker` is an abstract
base class. Each desk writes `answer`, and calls `_pass_on` for a customer it does not
serve. The next desk is `CallTaker | None`: when there is none, `_pass_on` tells the
customer "No desk can answer you." instead of failing. `next_desk` is a read-only property,
so a test can see that the VIP desk is the last one.

**A desk tests the customer's class.** `isinstance(customer, GoldCustomer | StandardCustomer)`
is the gold desk's rule.

![Three customers along the chain](uml/Chain%20of%20Responsibility%20-%20Call%20Center%20-%20Sequence%20Diagram.png)

The sequence diagram follows the three customers of the `callcenter` run: the standard desk
answers the standard customer and passes the gold customer to the gold desk, and the VIP
customer goes on through the gold desk to the VIP desk.

## One run per slide

| Run name | Function | What it prints |
|---|---|---|
| `callcenter` | `desks.call_center` | Each customer reaching the first desk that serves them |
| `callcenter-vip-first` | `desks.vip_first` | The VIP desk first: it answers all three customers |

Both runs send the same three customers, so their output is the same on every run. The
tests check it line by line.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/chain_of_responsibility/test_call_center.py

uv run python -m dev.kaldiroglu.chain_of_responsibility callcenter
uv run python -m dev.kaldiroglu.chain_of_responsibility callcenter-vip-first
```
