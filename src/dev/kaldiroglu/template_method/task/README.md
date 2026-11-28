*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Template Method — a repeated task

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A general algorithm for a task that repeats: prepare, then before, the task and after as
many times as asked, with a wait between repetitions, then clean up. Everything is in
`repeated.py`.

![A repeated task](uml/Template%20Method%20-%20Task%20-%20Class%20Diagram.png)

| Name | GoF role | What it does |
|---|---|---|
| `Task` | AbstractClass | A dataclass and an `abc.ABC`, with `interval`, `repetition` and `stop`. |
| `Task.run` | template method | Marked `@final`. |
| `Task._do_task` | primitive operation | `@abstractmethod`: every task must write it. |
| `_prepare`, `_before`, `_after`, `_clean` | hooks | Each prints a line by default. |
| `Fax`, `Scan` | ConcreteClass | Write `_do_task` only. |
| `Print` | ConcreteClass | Also overrides the `_prepare` and `_clean` hooks. |
| `client_task()`, `print_ten_times()` | Client | A print task, ten times, one second apart. |

`run` waits only between repetitions, not after the last one. It waits with
`stop.wait(interval)`. `stop` is a `threading.Event`, so another thread can end the wait
at once by setting it. `run` then stops repeating, still calls `_clean`, and leaves `stop`
set. If `_do_task` raises an exception, `_clean` is not called; that is the first question
of the exercise.

`print_ten_times()` runs a print task ten times with a one-second interval: nine waits,
so it takes about nine seconds. The `task` run prints the same lines with no wait, so it
ends at once.

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/template_method/test_task.py
uv run python -m dev.kaldiroglu.template_method task

# the client with its one-second waits
uv run python -c "from dev.kaldiroglu.template_method.task.repeated import print_ten_times; print_ten_times()"
```
