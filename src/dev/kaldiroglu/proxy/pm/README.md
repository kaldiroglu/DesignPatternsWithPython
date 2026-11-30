*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-30*

# Proxy — the Prime Minister, in four stages

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The main example of the Proxy pattern. A citizen wants to tell the Prime Minister about a
problem, and some calls should not reach her. Four modules: `pm1` and `pm2` are not the
pattern, `pm3` is, and `pm4` removes what `pm3` still gets wrong.

GoF's Intent (Proxy, p. 207): "Provide a surrogate or placeholder for another object to
control access to it."

## The modules

| Module | What it does | What is wrong with it |
|---|---|---|
| `pm1` | The citizen holds the Prime Minister; `PM` screens her own calls | The screening rule is inside the class it protects, and every citizen holds the Prime Minister herself |
| `pm2` | A `Proxy` class screens, and `PM` does one job | `Proxy` and `PM` share no type, so `Citizen` had to change: its attribute is `proxy: Proxy` |
| `pm3` | A `PM` protocol, `RealPM`, `ProxyPM`, and a `PMSecretary` that hands out the proxy | `Citizen` takes a `PMSecretary`, so the client changed. `ProxyPM` receives a `RealPM` that is already built, so the proxy delays nothing. `RealPM` is public |
| `pm4` | `ProxyPM` creates a private `_RealPM` on the first call it forwards, and `Citizen` takes a `PM` | Nothing. A refused call and `find_job` never create the Prime Minister |

![Without the pattern](uml/Proxy%20-%20Prime%20Minister%20(Problem)%20-%20Class%20Diagram.png)

![The pattern](uml/Proxy%20-%20Prime%20Minister%20-%20Class%20Diagram.png)

## The step that matters

Stage 2 looks like a proxy and is not one. Its `Citizen` is

```python
@dataclass(frozen=True)
class Citizen:
    name: str
    proxy: Proxy        # in stage 1 this was pm: PM
```

A stand-in the client can see is not a proxy. In `pm3` the attribute is `pm: PM` again, and
`PM` is a protocol that both `RealPM` and `ProxyPM` satisfy. In stage 1 `PM` was a class
with the same name. The screening happens, and the citizen does not know it does.

| GoF role | Class in `pm3` | Class in `pm4` |
|---|---|---|
| Subject | `PM`, a protocol | `PM`, a protocol |
| RealSubject | `RealPM` | `_RealPM` |
| Proxy | `ProxyPM` | `ProxyPM` |
| Client | `Citizen` | `Citizen` |

## Two kinds of proxy in one object

`ProxyPM` is a protection proxy (Proxy, Applicability, pp. 208–209): it decides whether the
real subject is called at all, and it answers `find_job` without forwarding. A decorator
does not do that. GoF say it in Related Patterns (p. 216): "A decorator adds one or more
responsibilities to an object, whereas a proxy controls access to an object."

In `pm3`, `PMSecretary` only delays creating the pair of objects, and it does that when a
citizen is created. That is a lazy factory, not a virtual proxy. In `pm4`, `ProxyPM` is a
virtual proxy as well: it starts with no `_RealPM` and creates one on the first call it
forwards.

GoF implementation issue 3 (Proxy doesn't always have to know the type of real subject),
p. 213, says why `pm4`'s proxy names the real class: "But if Proxies are going to
instantiate RealSubjects (such as in a virtual proxy), then they have to know the concrete
class."

## Choices worth seeing

- **The subject is a `typing.Protocol`**, marked `@runtime_checkable`. `RealPM` and
  `ProxyPM` do not inherit from it; they have its two methods, and mypy checks that they
  fit wherever a `PM` is expected. `tests/proxy/test_type_checker.py` shows mypy refusing
  `ProxyPM(None)`, and refusing a stage 2 `Proxy` where stage 1's `PM` is expected.
- **The citizens are frozen dataclasses**, so their attributes are declared with their
  types. The tests read those types with `typing.get_type_hints`: `proxy: Proxy` in stage 2,
  `pm: PM` in stages 3 and 4.
- **The real subject of `pm4` is `_RealPM`.** The leading underscore marks it private to its
  module. A test checks that only `ProxyPM` creates one and that no other module of the
  example names it.
- **Counters are plain attributes**, such as `calls_screened` and `calls_passed_on`, and
  `real_pm_created` is a property.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `pm1` | `pm1.everyone_gets_through` | 2 problems heard, 1 resolved, by the Prime Minister herself |
| `pm2` | `pm2.a_stand_in_with_no_shared_type` | 2 calls screened, 1 passed on, 1 heard |
| `pm3-screening` | `pm3.every_call_is_screened` | 2 screened, 1 passed on, 1 refused, and that she was created with the first citizen |
| `pm3-secretary` | `pm3.the_secretary_creates_the_pm` | `False`, then `True` after one citizen is created |
| `pm4` | `pm4.created_on_the_first_forwarded_call` | `False`, `False` after a refusal and `find_job`, then `True` after the first forwarded call |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/proxy/test_pm.py
uv run python -m dev.kaldiroglu.proxy pm1
uv run python -m dev.kaldiroglu.proxy pm2
uv run python -m dev.kaldiroglu.proxy pm3-screening
uv run python -m dev.kaldiroglu.proxy pm3-secretary
uv run python -m dev.kaldiroglu.proxy pm4
```
