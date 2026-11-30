*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-30*

# Tests — Proxy

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

91 pytest tests in six test modules, in one flat folder. They check every printed line and
every claim of the Proxy examples: the Prime Minister in four stages, the firewall, GoF's
image proxy, the four homework solutions, what mypy says about a proxy with no subject,
what each run prints, and that the runner starts every run.

A proxy earns its place by what it stops or delays, so the tests count what reached the
real subject: the calls the Prime Minister heard, the requests the gateway served, the
supplier's calls, the warehouse's questions, the documents opened, and the applications
created. A proxy that stopped forwarding, forwarded twice, or let a refused call through
fails a test.

All 91 are **unit tests**: no network, and no file written outside pytest's temporary
folder. Twelve of them start the runner in a separate Python process, as a trainer does in
class, and three run mypy. The folder runs in about one second.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_pm.py` | 21 | Stage 1: both calls reach the Prime Minister, who resolves one. Stage 2: one of two calls reaches her, `Proxy` does not inherit from `PM`, and the citizen's attribute is a `Proxy`. Stage 3: two screened, one passed on, one refused, and the citizen's attribute is the `PM` protocol; the real Prime Minister hears exactly the calls passed on; the proxy and the real one both satisfy `PM`, and the secretary hands out the proxy; the secretary creates it on the first `get_pm` and only once; `find_job` never reaches her; a request that asks only for a job is refused, and so is one that names only a cousin; the three faults of stage 3. Stage 4: a job alone and a cousin alone are each refused and create no Prime Minister; a refused call and `find_job` create no Prime Minister and the first forwarded call does; two forwarded calls create one, who resolves each once; `Citizen` names only `PM`; `_RealPM` is private, and only `ProxyPM` creates one. What the five runs print. |
| `test_network.py` | 9 | A permitted request reaches the gateway once; ftp to a `192` address and telnet from a `10.` address are refused and never reach it; a refused request is still logged; the gateway alone does what the proxy refuses; the server hands out the proxy, typed as `Network`; every name in the module is ASCII; `100.*` and `101.*` are not the `10.` network. What the run prints. |
| `test_images.py` | 8 | The extent is answered with no image created; the first draw creates the image, the second reuses it, and each draw is drawn once; each image is drawn at the size the page was laid out with; a missing image file is refused; the proxy and the image both satisfy `Graphic`; twenty figures are laid out with none read from disk. What the two runs print. |
| `test_homework.py` | 34 | Four test classes. `TestCachingProxy` (7): five requests, one supplier call; the cached answer is the supplier's; the cache is keyed by item; the entry lapses after the time to live; `invalidate`; a second request never reaches the supplier; the run. `TestRemoteProxy` (8): the answer is the warehouse's; one question, one round trip; six items, six round trips; the retry hides two failures and asks the warehouse once; a long outage costs three attempts and raises; the subject's signature says nothing about the network; each scenario of the run counts its own round trips; the run. `TestSmartReference` (8): no open before the first read, and one open after two; two holders, two closes, one real close; a second writer is refused; the lock is owned; use before `acquire` is refused; an extra close does nothing; both satisfy `Document`; the run. `TestLicenseProxy` (11): the fourth student is refused with her place in the queue; the refusal leaves no usable application; refusals create no application; a relaunch creates none; closing gives the seat to the head of the queue; the promoted student's application is created when she launches; launching twice takes one seat; `Application` says nothing about licenses; `VlsiDesigner` holds no `LicenseServer`; the run counts its refusals from the sessions; the run. |
| `test_type_checker.py` | 3 | mypy refuses `ProxyPM(None)`, word for word; accepts a proxy in front of a proxy in front of the real Prime Minister; refuses a stage 2 `Proxy` where a stage 1 citizen expects its `PM`. |
| `test_runner.py` | 16 | With no name, the runner lists all 12 runs, the summaries in one column. Each of the 12 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. There are 12 runs, each a different function. |
| **Total** | **91** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results. They read the
type hints of a class or a method, the members of a protocol, the base classes of a class,
the names in the syntax tree of a module, or the code of the example without its comments
and docstrings (`printed.tidy_code_of`).

- `test_stage_two_the_screening_moved_but_the_client_was_rewritten` proves that stage 2's
  `Proxy` has no base class but `object`, and that `Citizen`'s attributes are a `str` and a
  `Proxy`.
- `test_stage_three_the_client_holds_the_protocol` proves that stage 3's `Citizen.pm` is
  typed `PM`.
- `test_the_proxy_can_replace_the_real_pm_and_the_secretary_hands_out_the_proxy` proves
  that `PMSecretary.get_pm` returns a `PM`.
- `test_stage_three_still_has_three_faults` proves that stage 3's `Citizen` takes a
  `PMSecretary`.
- `test_stage_four_the_citizen_knows_only_the_protocol` proves that stage 4's `Citizen`
  takes a name and a `PM`, and that its code names neither `ProxyPM` nor `_RealPM`.
- `test_stage_four_the_real_pm_is_private_to_its_module` proves that `_RealPM()` is
  called once in `pm4`, inside `ProxyPM`, and that no other module of the example names
  `_RealPM`.
- `test_every_name_in_the_example_is_english` reads the syntax tree of `firewall` and
  proves that every name in it is ASCII.
- `test_clients_are_handed_the_proxy_never_the_gateway` proves that
  `NetworkServer.network` returns a `Network`.
- `test_the_signature_says_nothing_about_the_network` proves that `InventoryService` has
  one member, `stock_of`, which takes a `str` and returns an `int`.
- `test_the_students_code_names_application_and_nothing_about_licenses` proves that the
  members of `Application` are `launch`, `open` and `close`.
- `test_the_real_application_knows_nothing_about_licenses` proves that a `VlsiDesigner`
  holds no `LicenseServer` and that its code does not name one.

On 2026-11-30 each of these tests was tried against a changed copy of its module, and each
failed as it should, alone in the folder: stage 2's `Proxy` was made a subclass of `PM`;
stage 3's `Citizen.pm` was typed `Any`, and in a second try its `secretary` parameter;
`get_pm` was made to return `Any`; stage 4's `Citizen` was given a method that names
`ProxyPM`; the runner imported `_RealPM`; a loop variable of `firewall` was given a name
with a non-ASCII letter; `NetworkServer.network` was typed `ProxyServer`; `stock_of` was
given a parameter `timeout_millis: int = 0`; `Application` a method `seats_left`; and
`VlsiDesigner` an attribute `_server: LicenseServer | None`. Each file was then put back
and compared with `cmp`.

The same day each proxy was broken three ways: it stopped forwarding, it forwarded twice,
and it let a refused call through (or, for a virtual proxy, created its real subject too
early or more than once). Each break failed at least one test of its example.

The same day these were broken too, and each failure was the right one:
- an `Image` that always reads 800 by 600 failed the drawn-size test, a draw test and
  the demo run;
- a basket that reuses the first link failed the per-scenario test and the remote run;
- each stage 3 and stage 4 screen without its "job" rule, or without its "cousin" rule,
  failed only the test of that rule;
- a license run that counts the holders instead of the refusals failed the refusal test
  and the license run.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each run test
  compares the whole list.
- **Counted, not restated.** The real subject counts what reached it, or a test counts the
  objects a proxy holds with `printed.held_by`, or the lines the real subject printed.
  The remote tests give the proxy a warehouse that counts its questions.
- **No chance.** No run depends on the time, on random numbers or on the order of a set.
  The cache's clock is a `ManualClock`; the remote link counts its latency and its
  failures are scripted; nothing sleeps.
- **Shared state is reset.** The firewall's gateway and log are one object each, made when
  the module is imported, and the license and vault counters belong to their classes.
  Each test that uses them starts them at zero, as each run does.
- **The type checker as a witness.** `test_type_checker.py` writes a small module into
  pytest's temporary folder, runs `mypy.api` on it with `MYPYPATH` set to `src/`, and
  compares the error messages.

## Run it with

```bash
cd "Design Patterns with Python"

# all 91
uv run pytest tests/proxy

# one example
uv run pytest tests/proxy/test_pm.py

# the runner
uv run pytest tests/proxy/test_runner.py
```
