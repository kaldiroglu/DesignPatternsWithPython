*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Mediator — a traffic police officer at a junction

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

Cars approach a junction. They do not negotiate with each other: each one asks the traffic
police officer for permission to pass, and the officer lets one car through at a time.
Everything is in `junction.py`.

![The officer and the cars](uml/Mediator%20-%20Traffic%20-%20Class%20Diagram.png)

| Name | Role |
|---|---|
| `TrafficMediator` | Mediator, a protocol: `ask_permit_to_pass`, `done` |
| `TrafficPolice` | ConcreteMediator: keeps the junction busy or free, and the waiting cars in order |
| `Vehicle` | Colleague, a protocol: `approach`, `proceed`, `stop` |
| `Car` | ConcreteColleague; its `run` method runs on a thread of its own |
| `Junction` | The shared resource, a dataclass with `busy` |
| `five_cars()` | Client: five cars, each on its own thread |

A car asks once. If the junction is free, the officer tells it to proceed. If not, the
officer tells it to stop and adds it to a `collections.deque` of waiting cars, and the car
waits for its permit, a `threading.Event`. When a car is `done`, the officer takes the first
waiting car from the queue and tells it to proceed. So no car polls, cars pass in the order
they asked, and the junction stays busy while it passes from one car to the next.

**One lock for every decision.** Every car calls the officer from its own thread. The
officer holds one `threading.Lock` while it checks the junction and marks it busy, or puts
the car in the queue. Without the lock, two cars could both find the junction free. The
officer calls the car after it lets go of the lock.

**One line at a time.** Five threads print. Each car prints a whole line while it holds a
second lock, so two lines never mix.

The threads decide the order of the lines, so the output may change from run to run. The
tests check what does not change: each car asks once and passes once. A second test runs
200 threads against a junction that pauses after each read, and finds never more than one
car in the junction at once.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/mediator/test_traffic.py

uv run python -m dev.kaldiroglu.mediator traffic
```
