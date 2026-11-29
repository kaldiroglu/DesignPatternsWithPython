"""The Decorator as Python's standard library uses it: streams that wrap streams.

The `io` module is built in layers. A raw stream reads and writes bytes on a device, a
buffered stream wraps a raw one, and a text stream wraps a buffered one. `gzip.GzipFile`
wraps any binary file object and compresses what passes through. Each layer has the
members of a file and holds the layer under it:

| GoF role          | Standard library                                            |
|-------------------|-------------------------------------------------------------|
| Component         | `io.IOBase`, with `io.RawIOBase` and `io.BufferedIOBase`    |
| ConcreteComponent | `io.FileIO`: a raw stream on a file, wrapping nothing       |
| ConcreteDecorator | `io.BufferedWriter`, `io.BufferedReader` (they hold `raw`), |
|                   | `io.TextIOWrapper` (it holds `buffer`), `gzip.GzipFile`     |

There is no class in the role of GoF's abstract Decorator: each wrapper holds the stream
under it itself. Not every wrapper is a decorator, either: `pickle.Pickler` writes to a file
it is given, but it is not a stream, so nothing can wrap it in turn.

`write_invoice` and `read_invoice` are written once. They are run over two different stacks,
and the second one compresses the file. The two functions do not know this and were not
changed for it. The typed values are packed with `struct`, which is not a stream: it turns
each value into bytes and the functions hand those bytes to whatever stream they are given.

Two things the caller must still do. Each layer added on the way out needs its counterpart
on the way in, in the reverse order. And closing the outermost layer closes the layers under
it, except that `gzip.GzipFile` does not close a file object it was given, so that file is
closed by its own `with`.
"""

import gzip
import io
import struct
import tempfile
from pathlib import Path
from typing import BinaryIO

ITEMS = ("Effective Python", "Clean Coder", "Fluent Python", "Python Tricks",
         "Mastering Tkinter")
PRICES = (34.99, 29.99, 35.99, 32.99, 40.99)
UNITS = (2, 3, 6, 2, 5)
SEPARATOR = ":"
HEADER = "   - - - I N V O I C E - - -    "

EXPECTED_TOTAL = 646.82
"""What the invoice must add up to, so the run can check itself out loud."""


def _write_utf(out: BinaryIO, text: str) -> None:
    """A string as its length in two bytes, then its UTF-8 bytes."""
    data = text.encode("utf-8")
    out.write(struct.pack(">H", len(data)) + data)


def _write_chars(out: BinaryIO, text: str) -> None:
    """Each character as two bytes, high byte first."""
    out.write(text.encode("utf-16-be"))


def write_invoice(out: BinaryIO) -> None:
    """Writes the invoice. It knows about the format of the data and nothing else."""
    _write_utf(out, HEADER)
    for item, unit, price in zip(ITEMS, UNITS, PRICES, strict=True):
        _write_chars(out, f"{item}{SEPARATOR}\t")
        out.write(struct.pack(">i", unit))
        _write_chars(out, "\t")
        out.write(struct.pack(">d", price))
        _write_chars(out, "\n")


def _read(stream: BinaryIO, size: int) -> bytes:
    data = stream.read(size)
    if len(data) != size:
        raise EOFError(f"expected {size} bytes, got {len(data)}")
    return data


def _read_char(stream: BinaryIO) -> str:
    return _read(stream, 2).decode("utf-16-be")


def read_invoice(stream: BinaryIO) -> float:
    """Reads the invoice back, prints it, and returns its total."""
    (length,) = struct.unpack(">H", _read(stream, 2))
    print(_read(stream, length).decode("utf-8"))
    total = 0.0
    for _ in ITEMS:
        row = ""
        while (char := _read_char(stream)) != SEPARATOR:
            row += char
        row += char + _read_char(stream)  # the ':' and the '\t'
        (unit,) = struct.unpack(">i", _read(stream, 4))
        row += f"{unit}{_read_char(stream)}"  # the '\t'
        (price,) = struct.unpack(">d", _read(stream, 8))
        total += unit * price
        row += f"{price}{_read_char(stream)}"  # the '\n' that ends the row
        print(row, end="")
    return total


def write_plain(path: Path) -> None:
    """Writes the invoice through a buffer onto a file: `FileIO` under `BufferedWriter`."""
    with io.BufferedWriter(io.FileIO(path, "w")) as out:
        write_invoice(out)


def write_compressed(path: Path) -> None:
    """Writes the same invoice one layer deeper: `FileIO`, then `GzipFile`, then
    `BufferedWriter`. The compression sits under the buffer, so it compresses the finished
    bytes. No file name and a time of 0 in the gzip header keep the file the same each run."""
    with (io.FileIO(path, "w") as file,
          io.BufferedWriter(gzip.GzipFile(fileobj=file, mode="wb", filename="", mtime=0)) as out):
        write_invoice(out)


def read_plain(path: Path) -> float:
    with io.BufferedReader(io.FileIO(path)) as stream:
        return read_invoice(stream)


def read_compressed(path: Path) -> float:
    """Reads through the mirror image of the chain that wrote the file."""
    with (io.FileIO(path) as file,
          io.BufferedReader(gzip.GzipFile(fileobj=file, mode="rb")) as stream):
        return read_invoice(stream)


def _report(label: str, size: int, total: float) -> None:
    verdict = "total as expected" if abs(total - EXPECTED_TOTAL) < 0.005 else "TOTAL WRONG"
    print(f"{label}  total: ${total:.2f}  file: {size} bytes  [{verdict}]\n")


def two_stacks() -> None:
    """One invoice written over two stacks of streams, the second one compressed."""
    with tempfile.TemporaryDirectory() as folder:
        plain = Path(folder) / "invoice-plain.dat"
        compressed = Path(folder) / "invoice-gzip.dat"
        write_plain(plain)
        write_compressed(compressed)

        _report("plain  ", plain.stat().st_size, read_plain(plain))
        _report("gzipped", compressed.stat().st_size, read_compressed(compressed))

        saved = plain.stat().st_size - compressed.stat().st_size
        print(f"Compression saved {saved} bytes, and write_invoice() never learned about it.")
