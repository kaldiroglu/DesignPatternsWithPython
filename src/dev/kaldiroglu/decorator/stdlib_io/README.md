*Claude Opus 5.5 (claude-opus-5-5) — Created on 2026-11-29*

# Decorator — the standard library's streams

For further enquiry please contact Akin Kaldiroglu at akin@kaldiroglu.dev

The standard library's own Decorator. The `io` module is built in layers: a raw stream
reads and writes bytes on a file, a buffered stream wraps a raw one, and a text stream
wraps a buffered one. `gzip.GzipFile` wraps any binary file object and compresses what
passes through. The package is named `stdlib_io` so that it does not hide the `io` module.

![The standard library's streams](uml/Decorator%20-%20Standard%20Library%20Streams%20-%20Class%20Diagram.png)

| GoF role | Standard library |
|---|---|
| Component | `io.IOBase`, with `io.RawIOBase` and `io.BufferedIOBase` |
| ConcreteComponent | `io.FileIO`: a raw stream on a file, which wraps nothing |
| ConcreteDecorator | `io.BufferedWriter` (holds `raw`), `io.TextIOWrapper` (holds `buffer`), `gzip.GzipFile` (holds `fileobj`) |

No class is in the role of GoF's abstract Decorator: each wrapper holds the stream under it
itself. A `pickle.Pickler` writes to a stream, but it is not a stream, so nothing can wrap it.

## The invoice

`write_invoice` writes a header and five rows: each row is the item's characters, two bytes
each, a 4-byte count and an 8-byte price, packed with `struct`. `read_invoice` reads them
back and adds them up to $646.82. The two functions are written once and run over two stacks:

- `FileIO` under `BufferedWriter`: the file is 274 bytes.
- `FileIO`, then `GzipFile`, then `BufferedWriter`: the same invoice, compressed.

The functions did not change for the second stack and do not know about it. Two things the
caller must still do: read through the mirror image of the stack that wrote, and close the
file itself, because `GzipFile` does not close a file object it was given.

The gzip header has no file name and a time of 0, so the compressed file is the same on
every run.

## The runs

| Run name | Function | What it prints |
|---|---|---|
| `io` | `invoice.two_stacks` | The invoice read from both files, and the bytes saved |

## Run it with

```bash
cd "Design Patterns with Python"
uv run pytest tests/decorator/test_stdlib_io.py
uv run python -m dev.kaldiroglu.decorator io
```
