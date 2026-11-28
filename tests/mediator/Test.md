*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Tests — Mediator

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

55 pytest tests in six test modules, in one flat folder. They check every figure and every
printed line of the Mediator examples: the three chat designs without the pattern and the
private message that the guest client shows, the chat room, GoF's font dialog before and
after the pattern, the traffic police officer with one car and with 200 threads, the
homework, what each run prints, and that the runner starts every run.

All 55 are **unit tests**: no network and no files written. Twelve start the runner in a
separate Python process, as a trainer does in class. Two tests start real threads: the
traffic run's five cars, and 200 threads that ask one officer. The traffic run waits 0.1
seconds for each car, so it takes about half a second each time `test_runner.py` runs it,
in its own process and in the test's. The folder runs in under two seconds.

## What is tested

| Test module | Tests | What it checks |
|---|---|---|
| `test_chat_problem.py` | 12 | Stage one: four members hold 12 members between them, counted from their attributes, 3 each; a private message reaches only its receiver; a fifth member told only to Elif misses Burak's message, and the count is 14. Stage two: a new member is added once; the sender skips anyone who blocked it; the block rule is in `say` and in `whisper`, and not in `Directory`. Stage three: the bus delivers Elif's private message to Burak, Mert and Can, and the guest client shows it; a message to everyone; no client holds another client. What the three problem runs print. |
| `test_chat_solution.py` | 6 | The room delivers the private message to Mert only. After Mert blocks Burak, Burak's message goes to Elif and Can, and his private message goes nowhere. No participant holds another; a member holds the room; both fit the `Participant` protocol. What the three solution runs print. |
| `test_font_dialog.py` | 8 | The director holds each widget by its class and names each one in a `case`. Selecting a font fills the field and enables OK. Clearing the field disables OK. OK sets the font, and Cancel closes the dialog. Before the pattern each widget holds the next one; after it each widget holds only the director. Both designs give the same results. What the two gof runs print. |
| `test_traffic.py` | 6 | The officer tells the first waiting car to proceed; cars pass in the order they asked; the junction stays busy until the last car. 200 threads: every car passes, and never two in the junction at once. The traffic run: each of five cars asks once and passes once. `Car` names no `Junction` and has no loop, and the car and the officer fit their protocols. |
| `test_homework.py` | 9 | The bank queue pairs customers and tellers in arrival order, and neither holds the other. The control tower gives the runway to one aircraft at a time and refuses a clear from an aircraft not on it; each of its three public members holds the lock. The booking form enables Book only with a room, a date and people who fit, and warns when the room is too small. What the three homework runs print. |
| `test_runner.py` | 14 | With no name, the runner lists all 12 runs. Each of the 12 run names exits with status 0 and prints the same lines as its function. An unknown name exits with status 2. |
| **Total** | **55** | |

## Tests that check the code

These tests check a claim about the code itself, not about its results.

Several count what an object holds. `printed.held_by` returns the objects an object's
attributes refer to, with the items of a list, tuple, set, deque or `dict` attribute. The
12 references of stage one are counted this way, from the members themselves:
`test_twelve_references`, `test_a_fifth_member`, `test_no_client_knows_another`,
`test_everyone_holds_the_room`, `test_who_knows_whom` and `test_no_colleague_knows_another`.

Others read source code. `printed.tidy_code_of` takes a class or a function and returns
its code without comments and docstrings:

- `test_the_rules_are_in_the_sender` finds the block rule twice in `directory.Member`, once
  in `say` and once in `whisper`.
- `test_the_director_knows_its_widgets` finds one `case self.<name>:` for each widget in
  `FontDialogDirector.widget_changed`.
- `test_every_method_holds_the_lock` finds `with self._lock:` in each public member of
  `ControlTower`.

Two of them prove that some code contains no X:

- `test_the_rules_are_in_the_sender`: `Directory` has no `blocked`.
- `test_a_car_knows_only_the_mediator`: `Car` has no `Junction`, no `while` and no `for`.

On 2026-11-29 each was tried against a changed copy of the code, and each failed as it
should, alone in its module; the file was then put back and compared with `cmp`: a
`_ = member._blocked` in `Directory.add`; a `self._spare: Junction | None = None` in
`Car.__init__`; and, in two more tries, the car's wait for its permit written as a `while`
loop and as a `for` loop.

## The test with 200 threads

`test_one_at_a_time_under_threads` starts 200 threads, and each asks the officer to pass.
A small vehicle counts the cars in the junction: one more when the officer tells it to
proceed, one less when it leaves. Each car stays in the junction for 0.1 milliseconds, so
a second car let in at the same time would be counted.

The officer checks `busy` and sets it while it holds its lock. One interpreter runs one
thread's code at a time, and it rarely changes threads between that check and that step.
So against a plain `Junction`, an officer without the lock passed this test as well: 10
tries out of 10, in a trial on 2026-11-29. The test therefore uses `SlowJunction`, which
pauses for 0.1 milliseconds after each read of `busy`. A car that read "free" keeps that
answer while other cars read it too. With the lock, the 200 cars pass one at a time. On
2026-11-29 the lock was taken out of `ask_permit_to_pass` on purpose: the test failed three
times out of three, with 11 cars in the junction at once, and no other test failed. The
file was then put back and compared with `cmp`.

The test joins each thread with a timeout of 5 seconds, so a car that is never told to go
fails the test instead of stopping the run. It takes about 0.06 seconds.

## How the tests are written

- **Printed output.** `printed.by` returns the printed lines as a `list`, and each test
  compares the whole list. The traffic run is the exception: its threads decide the order,
  so its test counts the lines of each car, and `test_runner.py` compares its lines sorted,
  without the stops.
- **No random choices.** Every other run sends fixed messages and requests, so it prints
  the same lines each time.

## Run it with

```bash
cd "Design Patterns with Python"

# all 55
uv run pytest tests/mediator

# one module
uv run pytest tests/mediator/test_chat_problem.py

# one test
uv run pytest -k test_the_guest_shows_the_private_message
```
