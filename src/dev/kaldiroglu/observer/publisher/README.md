*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-28*

# Observer — magazines and subscribers

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A publisher prints magazines, and people and institutions subscribe to them. When a new
issue comes out, every subscriber receives it and reacts in its own way. Everything is in
`magazines.py`.

![Magazines and their subscribers](uml/Observer%20-%20Publisher%20-%20Class%20Diagram.png)

| Class | GoF role | What it does |
|---|---|---|
| `Publication` | Subject | Adds and removes subscribers, and sends each new issue to all of them. |
| `Subscriber` | Observer | A protocol: a `name` and `receive(publication)`. |
| `IndividualSubscriber` | ConcreteObserver | A frozen dataclass. Reads the issue. |
| `InstitutionalSubscriber` | ConcreteObserver | A frozen dataclass. Puts the issue on its shelf. |
| `Publisher` | Client | Holds Newsweek and FourFourTwo, and publishes one with today's date. |

**One class for both magazines.** Newsweek and FourFourTwo differ only in their names, so
they are two `Publication` objects, `publisher.newsweek` and `publisher.four_four_two`,
not two classes.

**A subscriber may leave while it receives an issue.** `publish` sends the issue to a copy
of the list, so the subscriber after it still receives the issue.

## One run

| Run name | Function | What it prints |
|---|---|---|
| `publisher` | `magazines.new_newsweek` | Akin and Sevgi read the new Newsweek, and BankOne puts it on the shelf. The date is today's. |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/observer/test_publisher.py
uv run python -m dev.kaldiroglu.observer publisher
```
