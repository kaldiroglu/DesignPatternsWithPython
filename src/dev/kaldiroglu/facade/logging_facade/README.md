*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Facade — a logging facade

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

A logging facade: application code logs through one small type, `Logger`, and never names
the engine that writes the records. The engine is chosen once, when the application
starts, by code that is not the code that logs.

The notification facade holds rules of its own. This facade holds none: which levels are
on, and where a record goes, is the engine's decision. That is why the engine can be
changed with no change to the code that logs. It is GoF implementation issue 1 (reducing
client-subsystem coupling), p. 188: "An alternative to subclassing is to configure a
Facade object with different subsystem objects."

## The modules

| Module | What it holds |
|---|---|
| `engines` | The subsystem: `LogLevel`, `LogEvent`, `format_message`, the `LoggingEngine` protocol, and three engines |
| `logger` | The Facade: the `Logger` protocol and `FacadeLogger` |
| `logger_factory` | `get_logger(name)`, `use_engine(engine)`, and the engine they share |
| `application` | A client that imports only `logger_factory` |
| `rebind` | The same calls, with the standard `logging` module behind the facade |

![A logging facade](uml/Facade%20-%20Logging%20-%20Class%20Diagram.png)

| GoF role | Name | What it does |
|---|---|---|
| Facade | `Logger`, `FacadeLogger` | Five level methods and five `is_..._enabled` checks |
| subsystem classes | `LogLevel`, `LogEvent`, `format_message`, `LoggingEngine` and the engines | Decide what is kept, format messages, write records |
| Client | `application` | Logs through the facade |

## How it works

- **A message has `{}` places.** `log.info("Loaded {} rows for user {}", 42, "john")`.
  `FacadeLogger` asks the engine first, and only then formats the message. A level that
  is off costs one check.
- **The `is_..._enabled` checks are on the facade for one reason.** Python works out every
  argument before the call, so an argument that costs time to build is guarded:
  `if log.is_debug_enabled(): log.debug("Full request dump: {}", dump())`.
- **`logger_factory` is a module, not a class.** Its two functions share one module-level
  engine. A Python module is created once, so the module itself is the single place that
  holds the choice. A logger keeps the engine that was chosen when it was created.
- **The three engines have the `LoggingEngine` protocol** and inherit nothing from it.
  `ConsoleLoggingEngine` prints the records at or above its threshold, and it is the
  engine until `use_engine` is called. `RecordingLoggingEngine` keeps them in memory, for
  tests. `StdlibLoggingEngine` passes each record to the standard `logging` module, under
  the same logger name.
- **The standard `logging` module splits its work the same way.** Code calls
  `logging.getLogger(name)`, and the handlers that the application adds decide where the
  records go. Until the application sets it up, it writes only `WARNING` and above. So
  `rebind` sets up one handler for the length of the run, writing `LEVEL: message` to
  standard error, and removes it afterwards.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `logging-console` | `application.log_with_the_default_engine` | Four records at `INFO` and above, and that `DEBUG` is off |
| `logging-rebind` | `rebind.rebind_to_the_standard_module` | A heading; the standard module writes the record to standard error |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/facade/test_logging_facade.py
uv run python -m dev.kaldiroglu.facade logging-console
uv run python -m dev.kaldiroglu.facade logging-rebind
```
