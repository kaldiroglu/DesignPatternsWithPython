"""GoF's stream example without the pattern: one subclass for each destination and
transformation.

Two destinations and two transformations already take six classes, and the transformations
multiply by the destinations: `CompressingSocketStream` has the body of
`CompressingFileStream`, with another base class. `CompressingASCII7FileStream` inherits
from `CompressingFileStream` and uses none of it, because the parent applies half of the
work and offers no place to add a step; its name and its body also fix the order of the two
transformations, so the other order would be two classes more, one for each destination.
"""

from dev.kaldiroglu.decorator.gof.stream_common import (
    DEFAULT_BUFFER_SIZE,
    PAYLOAD,
    Stream,
    compress,
    to_ascii7,
)


class FileStream(Stream):
    """Writes buffers to a "file": a list of blocks, so a test can read back what was
    written."""

    def __init__(self, buffer_size: int = DEFAULT_BUFFER_SIZE) -> None:
        super().__init__(buffer_size)
        self._blocks: list[str] = []

    def _handle_buffer_full(self) -> None:
        self._store(self._take_buffer())

    def _store(self, block: str) -> None:
        """Puts one block on "disk". A subclass transforms the buffer before calling this."""
        self._blocks.append(block)

    @property
    def blocks(self) -> tuple[str, ...]:
        return tuple(self._blocks)

    @property
    def contents(self) -> str:
        return "".join(self._blocks)


class SocketStream(Stream):
    """A second destination. It shows the second axis of the problem: each transformation
    must be written again for each destination."""

    def __init__(self, buffer_size: int = DEFAULT_BUFFER_SIZE) -> None:
        super().__init__(buffer_size)
        self._packets: list[str] = []

    def _handle_buffer_full(self) -> None:
        self._store(self._take_buffer())

    def _store(self, packet: str) -> None:
        """Sends one packet. A subclass transforms the buffer before calling this."""
        self._packets.append(packet)

    @property
    def packets(self) -> tuple[str, ...]:
        return tuple(self._packets)

    @property
    def contents(self) -> str:
        return "".join(self._packets)


class CompressingFileStream(FileStream):
    """A file stream that compresses."""

    def _handle_buffer_full(self) -> None:
        self._store(compress(self._take_buffer()))


class ASCII7FileStream(FileStream):
    """A file stream that converts to 7-bit ASCII."""

    def _handle_buffer_full(self) -> None:
        self._store(to_ascii7(self._take_buffer()))


class CompressingASCII7FileStream(CompressingFileStream):
    """A file stream that compresses and then converts to 7-bit ASCII.

    It inherits from `CompressingFileStream` and reuses nothing: the whole transformation is
    written again, because the parent applies half of it and has no place for a step.
    """

    def _handle_buffer_full(self) -> None:
        self._store(to_ascii7(compress(self._take_buffer())))


class CompressingSocketStream(SocketStream):
    """A socket stream that compresses: the body of `CompressingFileStream`, under another
    base class."""

    def _handle_buffer_full(self) -> None:
        self._store(compress(self._take_buffer()))


def one_subclass_per_pair() -> None:
    """GoF's stream example by subclassing."""
    print("--- problem: one subclass per (destination x transformation) ------------")
    file = CompressingASCII7FileStream()
    file.put_string(PAYLOAD)
    file.close()
    print(f"CompressingASCII7FileStream -> {file.contents}")

    socket = CompressingSocketStream()
    socket.put_string(PAYLOAD)
    socket.close()
    print(f"CompressingSocketStream     -> {socket.contents}")
    print("""Six classes exist to cover two destinations and two transformations.
CompressingSocketStream repeats the body of CompressingFileStream; only
the base class differs. The other order of the two transformations
would be two classes more, one for each destination.""")
