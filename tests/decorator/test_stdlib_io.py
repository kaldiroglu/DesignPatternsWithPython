"""The standard library's own Decorator: one invoice over a plain stack of `io` streams and
over a stack with `gzip.GzipFile` in it."""

import contextlib
import gzip
import io
import pickle
from collections.abc import Callable
from pathlib import Path

import pytest
from printed import by

from dev.kaldiroglu.decorator.stdlib_io import invoice


def _read_quietly(read: Callable[[Path], float], path: Path) -> float:
    """Reads the invoice back, and keeps what it prints out of the test's output."""
    with contextlib.redirect_stdout(io.StringIO()):
        return read(path)


def test_the_plain_stack_reads_back_the_invoice(tmp_path: Path) -> None:
    """the plain stack reads back the invoice it wrote"""
    path = tmp_path / "plain.dat"
    invoice.write_plain(path)

    assert _read_quietly(invoice.read_plain, path) == pytest.approx(invoice.EXPECTED_TOTAL,
                                                                     abs=0.005)


def test_compression_changes_the_bytes_and_not_the_invoice(tmp_path: Path) -> None:
    """adding a compressing layer changes the bytes and not the invoice"""
    plain, compressed = tmp_path / "plain.dat", tmp_path / "gzip.dat"
    invoice.write_plain(plain)
    invoice.write_compressed(compressed)

    assert compressed.stat().st_size < plain.stat().st_size
    assert compressed.read_bytes()[:2] == b"\x1f\x8b"  # the gzip magic number
    assert gzip.decompress(compressed.read_bytes()) == plain.read_bytes()
    assert _read_quietly(invoice.read_compressed, compressed) == pytest.approx(
        invoice.EXPECTED_TOTAL, abs=0.005)


def test_the_standard_library_streams_are_decorators(tmp_path: Path) -> None:
    """the library's streams have the roles the module gives them: each wrapper is a stream
    and holds a stream; the file stream holds none; a pickler writes to a stream and is
    not one"""
    path = tmp_path / "roles.dat"
    with io.FileIO(path, "w") as file:
        buffered = io.BufferedWriter(file)
        text = io.TextIOWrapper(buffered, encoding="utf-8")
        zipped = gzip.GzipFile(fileobj=file, mode="wb", filename="", mtime=0)

        assert buffered.raw is file
        assert text.buffer is buffered
        assert zipped.fileobj is file
        for wrapper in (buffered, text, zipped):
            assert isinstance(wrapper, io.IOBase)
        assert isinstance(file, io.RawIOBase)
        assert not any(hasattr(file, holder) for holder in ("raw", "buffer", "fileobj"))
        assert isinstance(zipped, io.BufferedIOBase)
        assert not isinstance(pickle.Pickler(buffered), io.IOBase)

        zipped.close()
        text.detach()
        buffered.detach()


def test_closing_gzip_leaves_the_file_open(tmp_path: Path) -> None:
    """`GzipFile` does not close a file object it was given, so the module closes the file
    with a `with` of its own"""
    with io.FileIO(tmp_path / "left-open.gz", "w") as file:
        gzip.GzipFile(fileobj=file, mode="wb", filename="", mtime=0).close()

        assert not file.closed


def test_the_plain_file_is_274_bytes() -> None:
    """the plain stack writes 2 + 32 header bytes and five rows of characters, an int and a
    float"""
    out = io.BytesIO()
    invoice.write_invoice(out)
    rows = sum(2 * len(f"{item}:\t\t\n") + 4 + 8 for item in invoice.ITEMS)

    assert len(out.getvalue()) == 2 + len(invoice.HEADER) + rows == 274


# What the runs print


def _gzipped_size(data: bytes) -> int:
    """The size of `data` in a gzip file with no file name and a time of 0.

    The compressed size depends on the zlib version, so the test works it out here instead
    of writing it in.
    """
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", filename="", mtime=0) as stream:
        stream.write(data)
    return len(out.getvalue())


def test_invoice_two_stacks_prints_the_slide() -> None:
    """the invoice read back from both stacks, and the bytes saved"""
    plain = io.BytesIO()
    invoice.write_invoice(plain)
    size = len(plain.getvalue())
    gzipped = _gzipped_size(plain.getvalue())
    assert gzipped < size
    assert by(invoice.two_stacks) == [
        "   - - - I N V O I C E - - -    ",
        "Effective Python:\t2\t34.99",
        "Clean Coder:\t3\t29.99",
        "Fluent Python:\t6\t35.99",
        "Python Tricks:\t2\t32.99",
        "Mastering Tkinter:\t5\t40.99",
        f"plain    total: $646.82  file: {size} bytes  [total as expected]",
        "",
        "   - - - I N V O I C E - - -    ",
        "Effective Python:\t2\t34.99",
        "Clean Coder:\t3\t29.99",
        "Fluent Python:\t6\t35.99",
        "Python Tricks:\t2\t32.99",
        "Mastering Tkinter:\t5\t40.99",
        f"gzipped  total: $646.82  file: {gzipped} bytes  [total as expected]",
        "",
        f"Compression saved {size - gzipped} bytes, and write_invoice() never learned about it.",
    ]
