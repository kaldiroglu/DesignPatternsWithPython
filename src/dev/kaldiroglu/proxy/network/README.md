*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-30*

# Proxy — a firewall

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Written for a Design Patterns seminar in May 2009. It makes the same point as the Prime
Minister example, in a domain with no people in it: the pattern controls access.

![The firewall](uml/Proxy%20-%20Network%20-%20Class%20Diagram.png)

## The module

`firewall` holds everything:

| GoF role | Class |
|---|---|
| Subject | `Network`, a protocol with `telnet` and `ftp` |
| RealSubject | `Gateway` |
| Proxy | `ProxyServer` |
| Client | the run, which gets its `Network` from `NetworkServer` |

`ProxyServer` has the methods of `Network` and holds a `Network`. Every request is logged,
then checked, then forwarded. A refused request raises `ForbiddenAccessError` and never
reaches the `Gateway`. The rules are two: no ftp to an address that starts with `192`, and
no telnet from the `10.` network.

`NetworkServer.network` is typed as `Network`, so a client cannot tell that it holds the
proxy, and no client is given the gateway.

## What the tests show

- The rule lives in the proxy and only there. A test calls the gateway directly with the
  forbidden request, and it succeeds.
- A refused request is still logged: the proxy saw a request it did not pass on.
- The gateway counts its calls, so "never reached the gateway" is a number, not a claim.
- The telnet rule is about the `10.` network: `100.64.0.1` and `101.2.3.4` get through.

## Choices worth seeing

- **One object of each, made when the module is imported.** The gateway, the log and the
  server are the module's `gateway`, `logger` and `server`. A module is made once, so every
  client shares them. `ProxyServer` takes the gateway and the log as arguments, with these
  as defaults, so a test can pass its own.
- **The log keeps its entries** as well as printing them, so a test can read what was
  logged. It does not print the time, so every run prints the same lines.
- **The rules are a `match`** on the protocol, with a guard for each address.

## The run

| Run name | Function | What it prints |
|---|---|---|
| `network` | `firewall.three_requests` | Three requests logged, two refused, one that reached the gateway |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/proxy/test_network.py
uv run python -m dev.kaldiroglu.proxy network
```
