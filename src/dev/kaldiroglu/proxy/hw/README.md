*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-30*

# Proxy — the homework solutions

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The other examples show a virtual proxy (`gof`) and two protection proxies (`pm` and
`network`). These four cover the kinds they do not, so that all four of the kinds GoF name
in Applicability (pp. 208–209) appear in the course, and one kind they do not name. Try
them before you read them.

## The modules

| Module | Homework | Kind | What the code shows |
|---|---|---|---|
| `pricing` | 1 | caching (not named by GoF) | five requests cost one supplier call, and invalidation is the hard half |
| `remote` | 2 | remote | one call is one round trip; a six-line basket is six round trips, 720 ms |
| `vault` | 3 | smart reference | two holders, two closes, one real close |
| `license` | 4 | protection, virtual and smart reference in one class | 3 seats and 5 students: 2 refusals and no application built for them |

## Homework 1 — a caching proxy

![The caching proxy](uml/Proxy%20-%20Pricing%20(Homework)%20-%20Class%20Diagram.png)

The supplier charges for every call. `CachingPriceProxy` answers a repeated question from
its cache while the entry is younger than the time to live, and asks the supplier
otherwise. Five identical requests cost one call.

The saving is easy to show. The exercise is the other half: for up to one time to live,
the proxy returns a price the supplier has already changed. No pattern fixes that;
somebody has to decide how old a price the business can accept. `invalidate` throws one
entry away by hand.

The clock is passed in, a `ManualClock` that moves only when told, so the tests check the
expiry without sleeping. Money is `Decimal`, held to two places.

## Homework 2 — a remote proxy

![The remote proxy](uml/Proxy%20-%20Remote%20(Homework)%20-%20Class%20Diagram.png)

GoF's first kind (Proxy, Applicability, p. 208): "A remote proxy provides a local
representative for an object in a different address space."

`InventoryService.stock_of` says nothing about latency, failure or timeouts, and that
silence is the exercise. A loop that costs nothing against a local object costs a round
trip on every pass. The proxy did its job, it made a remote object look local, and that is
how the mistake is made.

No network is opened. `Link` stands in for it, in the same process: it adds the latency to
a count instead of sleeping, and its failures are scripted with `fail_next`, so every run
gives the same output. The proxy tries three times. The retry hides a short outage, and
makes a long one cost every attempt.

## Homework 3 — a smart reference

![The smart reference](uml/Proxy%20-%20Vault%20(Homework)%20-%20Class%20Diagram.png)

GoF's fourth kind (Proxy, Applicability, p. 209): "A smart reference is a replacement for
a bare pointer that performs additional actions when an object is accessed." GoF list
three such actions, and `DocumentHandle` does all three:

- it counts its holders, so the document closes only when the last holder lets go;
- it opens the stored document on the first read or write: a virtual proxy inside the
  smart reference;
- it keeps a write lock, so a second writer is refused instead of writing over the first.

`close()` on the handle does not mean "close it". It means "I am finished with it". The
handle counts its holders itself, in `holders`, and nothing depends on how the language
counts references to an object.

## Homework 4 — a license proxy

![The license proxy](uml/Proxy%20-%20License%20(Homework)%20-%20Class%20Diagram.png)

A university buys three seats of an expensive application. Five students want to work. A
program has to find a free seat before it starts anything.

One class, `LicenseProxy`, is three of GoF's four kinds at once, and naming all three is
the exercise:

| Kind | What it does here |
|---|---|
| Protection | `launch()` raises `NoLicenseAvailableError` when every seat is taken: an error, not a half-started application |
| Virtual | the real application is not created until a seat is granted, so a refused student costs no object |
| Smart reference | `close()` gives the seat back, and the student who waited longest gets it |

The decision is what a refusal looks like. A disabled application, or a caller that waits
forever, is worse than a clear no with a place in the queue. The error carries that
place, `position`.

The tests settle it: 3 seats and 5 students give 3 sessions, 2 refusals and 3
applications. Three refusals in a row create nothing. Closing a seat gives it to the head
of the queue, in order, and that student's application is created only when she launches.

`LicenseServer` is not the pattern. It is the resource that is rationed. The pattern is
`LicenseProxy`, in front of the application, and the student's code names `Application`,
which says nothing about a license.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `hw-pricing` | `pricing.five_requests` | 1 supplier call and 4 hits for five requests, then 2 calls after the time to live |
| `hw-remote` | `remote.a_six_line_basket` | 1 round trip for one call, the round trips after the basket, and 3 round trips after two failures |
| `hw-vault` | `vault.two_holders` | No open before the first read, a refused second writer, one real close |
| `hw-license` | `license.three_seats_five_students` | 3 sessions, 2 refusals, 3 applications; then Deniz gets Ayse's seat, and 4 |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/proxy/test_homework.py
uv run python -m dev.kaldiroglu.proxy hw-pricing
uv run python -m dev.kaldiroglu.proxy hw-remote
uv run python -m dev.kaldiroglu.proxy hw-vault
uv run python -m dev.kaldiroglu.proxy hw-license
```
