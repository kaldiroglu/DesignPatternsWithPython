"""GoF's stream example with the pattern (Known Uses, pp. 183-184).

| GoF role          | Class                                  |
|-------------------|----------------------------------------|
| Component         | `Stream`                               |
| ConcreteComponent | `FileStream`, `SocketStream`           |
| Decorator         | `StreamDecorator`                      |
| ConcreteDecorator | `CompressingStream`, `ASCII7Stream`    |

A stream decorator has a buffer of its own. When the buffer fills, it transforms what is in
it and hands it to the stream it wraps, which buffers it in turn. So the data flows outward
through the chain, one transformation for each link. GoF's client on p. 184 builds the
chain the same way: `CompressingStream(ASCII7Stream(FileStream()))`.
"""

from dev.kaldiroglu.decorator.gof import stream_problem
from dev.kaldiroglu.decorator.gof.stream_common import (
    DEFAULT_BUFFER_SIZE,
    PAYLOAD,
    Stream,
    compress,
    to_ascii7,
)


class FileStream(Stream):
    """A ConcreteComponent: it writes blocks and does nothing else. No subclass of it is
    needed."""

    def __init__(self, buffer_size: int = DEFAULT_BUFFER_SIZE) -> None:
        super().__init__(buffer_size)
        self._blocks: list[str] = []

    def _handle_buffer_full(self) -> None:
        self._blocks.append(self._take_buffer())

    @property
    def blocks(self) -> tuple[str, ...]:
        return tuple(self._blocks)

    @property
    def contents(self) -> str:
        return "".join(self._blocks)


class SocketStream(Stream):
    """A second ConcreteComponent. It costs one class, and every decorator works with it at
    once: `CompressingStream(SocketStream())` needs no new code."""

    def __init__(self, buffer_size: int = DEFAULT_BUFFER_SIZE) -> None:
        super().__init__(buffer_size)
        self._packets: list[str] = []

    def _handle_buffer_full(self) -> None:
        self._packets.append(self._take_buffer())

    @property
    def packets(self) -> tuple[str, ...]:
        return tuple(self._packets)

    @property
    def contents(self) -> str:
        return "".join(self._packets)


class StreamDecorator(Stream):
    """The Decorator of GoF's stream example (p. 183): it maintains a reference to a
    component stream and forwards to it.

    `close` is the detail people forget: a decorator must flush its own buffer and then
    close what it wraps, or the last block is lost.
    """

    def __init__(self, component: Stream, buffer_size: int = DEFAULT_BUFFER_SIZE) -> None:
        super().__init__(buffer_size)
        self._component = component

    def _forward(self, data: str) -> None:
        """Passes a transformed buffer on to the wrapped stream."""
        self._component.put_string(data)

    def _handle_buffer_full(self) -> None:
        self._forward(self._take_buffer())  # the plain decorator changes nothing

    def close(self) -> None:
        super().close()
        self._component.close()


class CompressingStream(StreamDecorator):
    """A ConcreteDecorator: compresses the buffer on its way out. It works with a file, a
    socket or another decorator, because it needs only a `Stream`."""

    def _handle_buffer_full(self) -> None:
        self._forward(compress(self._take_buffer()))


class ASCII7Stream(StreamDecorator):
    """A ConcreteDecorator: converts the buffer to 7-bit ASCII on its way out."""

    def _handle_buffer_full(self) -> None:
        self._forward(to_ascii7(self._take_buffer()))


def two_decorators_over_any_destination() -> None:
    """GoF's stream example by decorating."""
    print("--- solution: two decorators over any destination -----------------------")
    file_sink = FileStream()
    chain = CompressingStream(ASCII7Stream(file_sink))
    chain.put_string(PAYLOAD)
    chain.close()
    print(f"CompressingStream(ASCII7Stream(FileStream()))  -> {file_sink.contents}")

    socket_sink = SocketStream()
    socket_chain = CompressingStream(socket_sink)
    socket_chain.put_string(PAYLOAD)
    socket_chain.close()
    print(f"CompressingStream(SocketStream())              -> {socket_sink.contents}")

    reversed_sink = FileStream()
    reversed_chain = ASCII7Stream(CompressingStream(reversed_sink))
    reversed_chain.put_string(PAYLOAD)
    reversed_chain.close()
    print(f"ASCII7Stream(CompressingStream(FileStream()))  -> {reversed_sink.contents}")
    print("""Four classes cover every destination, every transformation and every
order — including the order in the last line, which nobody had to
anticipate when the decorators were written.

Compare the last two file results: folding "aä" to "aa" creates a run
that compression can only exploit if it runs after the folding, so the
same two decorators in the other order produce different bytes. Under
subclassing, that second order is another class; here it is another
pair of parentheses.""")


def client_chain() -> None:
    """GoF's chain of p. 184 over a file, and one decorator over a socket."""
    file = FileStream()
    out = CompressingStream(
        ASCII7Stream(file))
    out.put_int(12)
    out.put_string(" aaa café")
    out.close()
    print(f"file now holds   : {file.contents}")

    socket = SocketStream()
    same_decorator = CompressingStream(socket)
    same_decorator.put_int(12)
    same_decorator.put_string(" aaa café")
    same_decorator.close()
    print(f"socket now holds : {socket.contents}")


def both_designs() -> None:
    """GoF's stream example both ways: by subclassing, then by decorating."""
    rule = "=" * 72
    print(f"{rule}\nGoF Known Uses (pp. 183–184) — compressing and encoding a stream\n{rule}")
    print(f"\npayload: {PAYLOAD}")
    print()
    stream_problem.one_subclass_per_pair()
    print()
    two_decorators_over_any_destination()
