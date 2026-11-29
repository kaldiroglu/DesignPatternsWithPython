"""A logging facade: code logs through a `Logger` and never names the engine that writes the
records. The engine is chosen once, when the application starts.

`engines` holds the subsystem: the levels, the event, the message formatter, the
`LoggingEngine` protocol and three engines, one of them backed by the standard `logging`
module. `logger` holds the Facade, `Logger` and `FacadeLogger`. `logger_factory` hands out
loggers and keeps the engine they use. `application` is a client that names only the
facade, and `rebind` changes the engine behind the same client code.
"""
