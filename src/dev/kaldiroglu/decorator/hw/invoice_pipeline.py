"""Homework 1: an invoice pipeline. Gzip, encrypt, a header and a checksum, in any subset,
for each customer.

| GoF role          | Class                                                   |
|-------------------|---------------------------------------------------------|
| Component         | `Pipeline`, a protocol with `process` and `undo`        |
| ConcreteComponent | `PlainInvoice`                                          |
| Decorator         | `PipelineStage`                                         |
| ConcreteDecorator | `Compressed`, `Encrypted`, `WithHeader`, `Checksummed`  |

`process` and `undo` are both on the Component, so the chain that reads is the mirror of the
chain that writes by its structure, not by a rule the caller must remember. Two orders of
the four stages are wrong, and nothing in the types says so: encrypted bytes do not
compress, and a checksum is worth having only over the bytes that travel, so it belongs
outermost.
"""

import gzip
import hashlib
import random
from abc import ABC, abstractmethod
from typing import Protocol, final, runtime_checkable

CUSTOMER_KEY = 20260728
DIGEST_LENGTH = 32


@runtime_checkable
class Pipeline(Protocol):
    """The Component: something that transforms a block of bytes, and can undo it."""

    def process(self, data: bytes) -> bytes: ...

    def undo(self, data: bytes) -> bytes: ...


class PlainInvoice:
    """The ConcreteComponent: the invoice bytes, untouched. It never changed while the four
    requirements arrived."""

    def process(self, data: bytes) -> bytes:
        return data

    def undo(self, data: bytes) -> bytes:
        return data


class PipelineStage(ABC):
    """The Decorator: one stage of the pipeline. It is a `Pipeline` and holds a `Pipeline`.

    `process` and `undo` nest the other way round on purpose. On the way out this stage runs
    after the inner one; on the way back, before it. That makes the read chain the exact
    mirror of the write chain.
    """

    def __init__(self, inner: Pipeline) -> None:
        self._inner = inner

    @abstractmethod
    def _forward(self, data: bytes) -> bytes:
        """What this stage adds on the way out."""

    @abstractmethod
    def _backward(self, data: bytes) -> bytes:
        """What this stage removes on the way back."""

    @final
    def process(self, data: bytes) -> bytes:
        return self._forward(self._inner.process(data))

    @final
    def undo(self, data: bytes) -> bytes:
        return self._inner.undo(self._backward(data))


class Compressed(PipelineStage):
    """Gzips on the way out, and gunzips on the way back."""

    def _forward(self, data: bytes) -> bytes:
        return gzip.compress(data, mtime=0)

    def _backward(self, data: bytes) -> bytes:
        return gzip.decompress(data)


class Encrypted(PipelineStage):
    """Combines the bytes by exclusive-or with a key stream made from the customer's key.

    This is not encryption, and must never be used as such. It is here because it has the
    one property the exercise needs, which real encryption also has: its output looks
    random, so it does not compress. What the homework teaches about order follows from that
    property, not from the algorithm.
    """

    def __init__(self, inner: Pipeline, key: int) -> None:
        super().__init__(inner)
        self._key = key

    def _xor(self, data: bytes) -> bytes:
        stream = random.Random(self._key).randbytes(len(data))
        return bytes(a ^ b for a, b in zip(data, stream, strict=True))

    def _forward(self, data: bytes) -> bytes:
        return self._xor(data)

    def _backward(self, data: bytes) -> bytes:
        return self._xor(data)  # exclusive-or undoes itself


class WithHeader(PipelineStage):
    """Puts a fixed customer header in front, and takes it off on the way back."""

    def __init__(self, inner: Pipeline, header: str) -> None:
        super().__init__(inner)
        self._header = f"{header}\n".encode()

    def _forward(self, data: bytes) -> bytes:
        return self._header + data

    def _backward(self, data: bytes) -> bytes:
        if not data.startswith(self._header):
            raise ValueError("header missing: this chain is not the mirror "
                             "of the one that wrote the file")
        return data.removeprefix(self._header)


class ChecksumError(ValueError):
    """The checksum carried in the data is not the checksum of the data: it was changed."""


class Checksummed(PipelineStage):
    """Appends a SHA-256 of everything under it, and checks it on the way back.

    Where this stage sits is the whole exercise. A checksum covers only the bytes it saw, so
    it belongs outermost. Under the compression it certifies bytes nobody sends.
    """

    def _forward(self, data: bytes) -> bytes:
        return data + sha256(data)

    def _backward(self, data: bytes) -> bytes:
        if len(data) < DIGEST_LENGTH:
            raise ValueError("too short to carry a checksum")
        payload, found = data[:-DIGEST_LENGTH], data[-DIGEST_LENGTH:]
        if sha256(payload) != found:
            raise ChecksumError("checksum does not match: the file was altered")
        return payload


def sha256(data: bytes) -> bytes:
    """The digest of any block, so a test can show what a chain did and did not cover."""
    return hashlib.sha256(data).digest()


def sample_invoice() -> bytes:
    """An invoice of 40 lines that repeat, as real invoices do: that is why compression is
    worth having."""
    lines = [f"item {line}  qty 2  unit 34.99  vat 20%  total 83.98\n" for line in range(1, 41)]
    return ("INVOICE 4417\n" + "".join(lines)).encode()


def header() -> Pipeline:
    return WithHeader(PlainInvoice(), "CUSTOMER 4417")


def two_orders() -> None:
    """The same four stages in two orders, and the bytes each one sends."""
    invoice = sample_invoice()
    print(f"plain invoice                          {len(invoice)} bytes")

    # The order the customer asked for, and the order that is right.
    correct = Checksummed(Encrypted(Compressed(header()), CUSTOMER_KEY))
    # The same four stages, two of them swapped.
    wrong = Checksummed(Compressed(Encrypted(header(), CUSTOMER_KEY)))

    good = correct.process(invoice)
    bad = wrong.process(invoice)
    print(f"compress, then encrypt                 {len(good)} bytes")
    print(f"encrypt, then compress                 {len(bad)} bytes")
    print(f"cost of getting the order wrong        {len(bad) - len(good)} bytes")
    print()
    print("Encrypted bytes are high-entropy, so compressing them afterwards")
    print("achieves nothing. The type checker has no opinion about this.")

    same = correct.undo(good) == invoice
    print(f"\nround trip through the mirror chain:  {'byte-identical' if same else 'FAILED'}")
